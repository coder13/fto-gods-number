// Batch a fixed edge and named palette over all opposite palettes and corners.
// The opening generator is the depth-3 edge-guided rule from guided.cpp.
#define GUIDE_LIBRARY
#include "guided.cpp"
#include <zlib.h>
#include <climits>

namespace batch {
using namespace guide;
constexpr U POP=369600;
constexpr L TOTAL=L(POP)*Cc;
U pal(const State& x,U side){
    U v=0,k=0;
    for(U f:faces[side])for(U j=36+3*f;j<39+3*f;j++){
        U c=x[j];check(c>=36&&c<44,"palette color");
        check(part(j)==int(c==39||c==40||c==42||c==43),"palette side");
        v|=U(digit[c-36])<<(2*k++);
    }
    return v;
}
struct Lut {
    array<array<U,256>,3> v{};
    U operator()(U c)const{return v[0][c&255]|v[1][(c>>8)&255]|v[2][c>>16];}
    Lut()=default;
    Lut(const State& p,U side){
        U sites[12],n=0;
        for(U f:faces[side])for(U j=36+3*f;j<39+3*f;j++)sites[n++]=j;
        for(U out=0;out<12;out++){
            U src=find(sites,sites+12,p[sites[out]])-sites;
            check(src<12,"palette permutation support");
            for(U v0=0;v0<256;v0++)v[src/4][v0]|=((v0>>(2*(src%4)))&3)<<(2*out);
        }
    }
};
struct Index {
    vector<U> codeRank;
    vector<S> cornerAct;
    array<vector<U>,2> gid;
    array<vector<Lut>,2> coreLut,tritLut;
    vector<U> nativeSorted;
    vector<B> ledger;
    array<L,4> hist{TOTAL,0,0,0};
    Index(Side& a,Side& b):codeRank(1<<24,UINT_MAX),cornerAct(size_t(Cc)*Cc),
                           nativeSorted(Cc),ledger((TOTAL+3)/4,0){
        U nr=0;
        for(U v=0;v<(1<<24);v++){
            U lo=v&0x555555,hi=(v>>1)&0x555555;
            if(__builtin_popcount((~lo&~hi)&0x555555)!=3||
               __builtin_popcount((lo&~hi)&0x555555)!=3||
               __builtin_popcount((~lo&hi)&0x555555)!=3||
               __builtin_popcount((lo&hi)&0x555555)!=3)continue;
            codeRank[v]=nr++;
        }
        check(nr==POP,"balanced palette count");
        Side* sides[]={&a,&b};
        for(U s=0;s<2;s++){
            Side& q=*sides[s];
            for(auto& p:q.core)coreLut[s].emplace_back(p,1-s);
            for(auto& p:q.trit)tritLut[s].emplace_back(p,s);
        }
        // Build a single faithful corner-action table from the first side.
        vector<U> parent(Cc,UINT_MAX),via(Cc);parent[0]=0;
        for(U i=0;i<Cc;i++)for(U j=0;j<M;j++){
            U z=a.ca[i][j];
            if(parent[z]==UINT_MAX){parent[z]=i;via[z]=a.gen[j];check(i<z,"core BFS order");}
        }
        U home=cornerId.at(cornerCode(solved));
        vector<U> nativeToA(Cc,UINT_MAX);
        for(U c=0;c<Cc;c++){
            check(parent[c]!=UINT_MAX,"core tree");
            U k=cornerId.at(cornerCode(mul(solved,a.core[c])));
            check(nativeToA[k]==UINT_MAX,"corner core injectivity");nativeToA[k]=c;
        }
        check(nativeToA[home]==0,"corner identity");
        for(U s=0;s<2;s++)for(auto& p:sides[s]->core){
            U k=cornerId.at(cornerCode(mul(solved,p)));
            check(nativeToA[k]<Cc,"corner group inclusion");gid[s].push_back(nativeToA[k]);
        }
        for(U k=0;k<Cc;k++){
            S* row=cornerAct.data()+size_t(k)*Cc;row[0]=k;
            for(U c=1;c<Cc;c++)row[c]=moveCorner[via[c]][row[parent[c]]];
        }
        vector<Corner> sorted(corners,corners+Cc);sort(sorted.begin(),sorted.end());
        for(U i=0;i<Cc;i++)nativeSorted[cornerId.at(cornerCode(sorted[i]))]=i;
    }
    // 0 unseen, 1 <=23, 2 <=22, 3 <=21. Return whether the cell improved.
    bool record(U code,U corner,U cost){
        check(code<(1<<24)&&codeRank[code]<POP&&corner<Cc&&cost<=23,"cell");
        L ix=L(codeRank[code])*Cc+corner;
        U shift=2*(ix&3);B& cell=ledger[ix>>2];U old=(cell>>shift)&3;
        #ifdef CHEAP_THRESHOLDS
        if(cost>19)return false;
        U val=cost<=17?3:cost==18?2:1;
#else
        U val=cost<=21?3:cost==22?2:1;
#endif
        if(val<=old)return false;
        cell=B((cell&~(3<<shift))|(val<<shift));hist[old]--;hist[val]++;return true;
    }
    void controls(Side& a,Side& b){
        Side* s[]={&a,&b};mt19937_64 rng(872391);
        for(U n=0;n<2000;n++){
            U side=rng()%2,c=rng()%Cc,t=rng()%Tt,k=rng()%Cc;
            State x=mul(solved,rot[rng()%12]);
            for(U j=0;j<5;j++)x=mul(x,moves[rng()%16]);
            U native=cornerId.at(cornerCode(x));
            State y=mul(mul(x,s[side]->core[c]),s[1-side]->core[k]);
            U got=cornerAct[size_t(cornerAct[size_t(native)*Cc+gid[side][c]])*Cc+gid[1-side][k]];
            check(got==cornerId.at(cornerCode(y)),"corner action control");
            U source=pal(x,1-side);
            check(coreLut[side][c](source)==pal(mul(x,s[side]->core[c]),1-side),"core palette control");
            source=pal(x,side);
            check(tritLut[side][t](source)==pal(mul(x,s[side]->trit[t]),side),"trit palette control");
        }
    }
    void save(const char* path){
        // Independently recount all packed cells before persisting the ledger.
        array<array<U,4>,256> h{};
        for(U b=0;b<256;b++)for(U j=0;j<4;j++)h[b][(b>>(2*j))&3]++;
        array<L,4> n{};for(B b:ledger)for(U j=0;j<4;j++)n[j]+=h[b][j];
        check(n==hist,"packed histogram");
        if(string(path)=="-")return;
        gzFile out=gzopen(path,"wb1");check(out!=nullptr,"ledger open");
        for(size_t i=0;i<ledger.size();i+=1<<20){
            U n=min<size_t>(1<<20,ledger.size()-i);
            check(gzwrite(out,ledger.data()+i,n)==int(n),"ledger write");
        }
        check(gzclose(out)==Z_OK,"ledger close");
    }
};
string hexState(const State& x){
    const char* h="0123456789abcdef";string out;
    for(U v:x){out+=h[v>>4];out+=h[v&15];}return out;
}
struct Stats {
    L edge=0,fixed=0,raw=0,improved=0;
    array<L,4> rawCost{};
};
struct Emit {
    Index& index;Fast& f;U left,fixedSide;const State& target;
    Stats stats;ofstream& samples;array<U,4> sampled{};
    U checked=0;
    Emit(Index& ix,Fast& ff,U side,U fixed,const State& t,ofstream& out)
        :index(ix),f(ff),left(side),fixedSide(fixed),target(t),samples(out){}
    void run(const State& x,U frame,const string& word,Pair p){
        stats.edge++;
        bool fixedRight=fixedSide==1-left;U freeSide=1-fixedSide;
        const Posting& post=fixedRight?f.leftPost[p.r]:f.rightPost[p.l];
        U code=palette(x,fixedSide);
        auto lo=lower_bound(post.begin(),post.end(),make_pair(code,U(0)));
        auto hi=upper_bound(post.begin(),post.end(),make_pair(code,UINT_MAX));
        if(lo==hi)return;
        stats.fixed++;
        U native=cornerId.at(cornerCode(x));
        U freeBase=pal(x,freeSide);
        if(fixedRight)freeBase=index.tritLut[left][p.l](freeBase);
        for(auto it=lo;it!=hi;++it){
            U fixed=it->second;
            U fc=fixedRight?f.l.dist[fixed*Tt+p.l]:f.r.dist[fixed*Tt+p.r];
            if(word.size()+fc>23)continue;
            U room=23-word.size()-fc;
            // All free cores are enumerated, with exact shortest run prices.
            Side& freeRun=fixedRight?f.r:f.l;
            U ft=fixedRight?p.r:p.l,freeBoard=1-fixedSide;
            for(U free=0;free<Cc;free++){
                U cost=word.size()+fc+freeRun.dist[free*Tt+ft];
                if(freeRun.dist[free*Tt+ft]>room)continue;
#ifdef CHEAP_THRESHOLDS
                if(cost>19)continue;
#endif
                U c=fixedRight?fixed:free,d=fixedRight?free:fixed;
                U k1=index.cornerAct[size_t(native)*Cc+index.gid[left][c]];
                U k2=index.cornerAct[size_t(k1)*Cc+index.gid[1-left][d]];
                U corner=index.nativeSorted[k2];
                U dest;
                if(fixedRight)dest=index.coreLut[1-left][d](freeBase);
                else dest=index.tritLut[1-left][p.r](index.coreLut[left][c](freeBase));
                check(index.codeRank[dest]<POP,"free palette rank");
                stats.raw++;U bucket=cost<=21?3:cost==22?2:1;stats.rawCost[bucket]++;
                bool improved=index.record(dest,corner,cost);stats.improved+=improved;
                // Direct full-permutation controls and reproducible witness samples.
                bool sample=(sampled[bucket]<32)||(improved&&sampled[bucket]<128&&stats.raw%1048576==0);
                if(checked<4096||sample){
                    State y=mul(mul(mul(mul(x,f.l.core[c]),f.l.trit[p.l]),f.r.core[d]),f.r.trit[p.r]);
                    check(equal(y.begin()+24,y.begin()+36,target.begin()+24),"sample edge");
                    check(pal(y,fixedSide)==pal(target,fixedSide)&&pal(y,freeSide)==dest,"sample palettes");
                    check(cornerId.at(cornerCode(y))==k2,"sample corner");
                    checked++;
                    if(sample){
                        sampled[bucket]++;
                        string l=f.l.path(c,p.l),r=f.r.path(d,p.r);
                        L ix=L(index.codeRank[dest])*Cc+corner;
                        samples<<frame<<"\t"<<(word.empty()?"-":word)<<"\t"<<(l.empty()?"-":l)
                            <<"\t"<<(r.empty()?"-":r)<<"\t"<<hexState(y)<<"\t"<<ix<<"\t"<<cost<<"\t"<<left<<"\n";
                    }
                }
            }
        }
    }
};
}

#ifndef BATCH_LIBRARY
int main(int argc,char**argv)try{
    using namespace batch;
    check(argc==7,"model body.hex trials seed output-prefix ledger.gz|-");
    threads=2;many::init(argv[1],"/dev/null",0);
    ifstream bf(argv[2]);string h;bf>>h;check(h.size()==72,"body");
    State target=solved;for(U i=0;i<36;i++)target[24+i]=stoul(h.substr(2*i,2),nullptr,16);
    U trials=stoul(argv[3]);check(trials>0&&trials<=10000000,"trials");
    mt19937_64 rng(stoull(argv[4]));string out=argv[5];
    Side a(0),b(1);Fast ab(a,b,target,0),ba(b,a,target,1);
    Bridge bridge(ab,ba);Index ix(a,b);ix.controls(a,b);
    ofstream samples(out+".samples.tsv");Emit ea(ix,ab,0,1,target,samples),eb(ix,ba,1,1,target,samples);
    Emit* emit[]={&ea,&eb};Fast* orders[]={&ab,&ba};
    cerr<<"{\"event\":\"setup\",\"elapsed_s\":"<<seconds()<<",\"population\":"<<TOTAL
        <<",\"ledger_bytes\":"<<ix.ledger.size()<<"}\n";
    vector<U> next[16];
    for(U i=0;i<16;i++)for(U j=0;j<16;j++)
        if(i%8!=j%8&&(i%8<j%8||mul(moves[i],moves[j])!=mul(moves[j],moves[i])))next[i].push_back(j);
    const string hex="0123456789abcdef";
    for(U n:{5U,7U,9U,11U}){
        auto before=ix.hist;array<L,DEP+1> bridges{};
        for(U trial=0;trial<trials;trial++){
            U frame=rng()%12,m=rng()%16;array<U,11> word{};word[0]=m;
            Edge12 e=edgeOfState(mul(solved,rot[frame]));
            for(U j=0;j<n;j++){
                if(j){auto& v=next[m];m=v[rng()%v.size()];word[j]=m;}
                e=edgeMove(e,m);
            }
            string tail=bridge.path(e);if(tail=="#")continue;
            bridges[tail.size()]++;
            for(char z:tail)e=edgeMove(e,hex.find(z));
            string key;for(B v:e)key+=char(v+24);
            bool any=false;for(auto f:orders)if(f->byEdge.count(key))any=true;
            check(any,"bridge endpoint");
            State x=mul(solved,rot[frame]);string w;
            for(U j=0;j<n;j++){x=mul(x,moves[word[j]]);w+=hex[word[j]];}
            for(char z:tail){x=mul(x,moves[hex.find(z)]);w+=z;}
            for(U s=0;s<2;s++){
                auto p=orders[s]->byEdge.find(bytes(x,24,12));
                if(p!=orders[s]->byEdge.end())emit[s]->run(x,frame,w,p->second);
            }
        }
        cerr<<"{\"event\":\"batch\",\"base\":"<<n<<",\"trials\":"<<trials
            <<",\"new21\":"<<(ix.hist[3]-before[3])
            <<",\"new22\":"<<((ix.hist[2]+ix.hist[3])-(before[2]+before[3]))
            <<",\"new23\":"<<((TOTAL-ix.hist[0])-(TOTAL-before[0]))
            <<",\"elapsed_s\":"<<seconds()<<"}\n";
    }
    for(U s=0;s<2;s++){
        auto& v=emit[s]->stats;
        cerr<<"{\"event\":\"order\",\"side\":"<<s<<",\"edge_hits\":"<<v.edge
            <<",\"fixed_palette_hits\":"<<v.fixed<<",\"paid_representations\":"<<v.raw
            <<",\"ledger_improvements\":"<<v.improved<<",\"checked_full\":"<<emit[s]->checked<<"}\n";
    }
    samples.close();ix.save(argv[6]);
    rusage usage{};check(getrusage(RUSAGE_SELF,&usage)==0,"usage");
    cerr<<"{\"event\":\"stop\",\"hist\":["<<ix.hist[0]<<","<<ix.hist[1]<<","
        <<ix.hist[2]<<","<<ix.hist[3]<<"],\"maxrss_native\":"<<usage.ru_maxrss
        <<",\"elapsed_s\":"<<seconds()<<"}\n";
}catch(const exception& e){cerr<<e.what()<<"\n";return 1;}

#endif // BATCH_LIBRARY
