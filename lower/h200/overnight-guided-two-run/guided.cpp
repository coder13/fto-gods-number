// Edge-guided, costed two-run openings. A bounded reverse BFS on the 12-edge
// projection supplies up to three real moves to a compatible two-trit edge.
// Center postings then identify every compatible core pair exactly.
#define TWO_LIBRARY
#include "two_run.cpp"
#include <climits>
namespace guide {
using namespace two;
constexpr U E=239500800,DEP=3;
using Edge12=array<B,12>;
const U fact[]={1,1,2,6,24,120,720,5040,40320,362880,3628800,39916800,479001600};
U rankEdge(const Edge12& e){
    U mask=4095,rank=0,par=0;
    for(U i=0;i<12;i++){
        U v=e[i];check(v<12&&(mask&(1<<v)),"edge permutation");
        U n=__builtin_popcount(mask&((1<<v)-1));
        rank+=n*fact[11-i];par^=n&1;mask^=1<<v;
    }
    check(!par,"edge parity");return rank/2;
}
Edge12 unrank(U rank){
    check(rank<E,"edge rank");U v=rank*2,mask=4095,par=0;Edge12 e;
    for(U i=0;i<12;i++){
        U d=v/fact[11-i];v%=fact[11-i];par^=d&1;
        U m=mask;for(U j=0;j<d;j++)m&=m-1;
        check(m!=0,"unrank digit");U z=__builtin_ctz(m);e[i]=z;mask^=1<<z;
    }
    if(par)swap(e[10],e[11]);
    check(rankEdge(e)==rank,"rank round trip");return e;
}
Edge12 edgeOfState(const State& x){
    Edge12 e;for(U i=0;i<12;i++){check(x[24+i]>=24&&x[24+i]<36,"edge label");e[i]=x[24+i]-24;}return e;
}
Edge12 edgeMove(const Edge12& e,U m){
    Edge12 r;for(U i=0;i<12;i++)r[i]=e[moves[m][24+i]-24];return r;
}
struct Bridge {
    vector<B> via;
    array<L,DEP+1> hist{};
    Bridge(Order& a,Order& b):via(E,255){
        vector<U> q;
        for(auto o:{&a,&b})for(auto& entry:o->byEdge){
            Edge12 e;for(U j=0;j<12;j++)e[j]=B(entry.first[j])-24;
            U k=rankEdge(e);if(via[k]!=255)continue;
            via[k]=16;q.push_back(k);
        }
        sort(q.begin(),q.end());hist[0]=q.size();U lo=0;
        for(U d=1;d<=DEP;d++){
            U hi=q.size();
            for(U i=lo;i<hi;i++){
                Edge12 e=unrank(q[i]);
                for(U m=0;m<16;m++){
                    U v=rankEdge(edgeMove(e,m));
                    if(via[v]!=255)continue;
                    via[v]=m^8;q.push_back(v);
                }
            }
            hist[d]=q.size()-hi;lo=hi;
        }
    }
    string path(Edge12 e)const{
        string out;const string hex="0123456789abcdef";
        for(U k=0;;k++){
            U m=via[rankEdge(e)];
            if(m==255)return "#";
            if(m==16)return out;
            check(k<DEP&&m<16,"bridge depth");
            out+=hex[m];e=edgeMove(e,m);
        }
    }
};
U palette(const State& x,U side){
    U code=0;
    for(U f:faces[side])for(U j=36+3*f;j<39+3*f;j++){
        U v=x[j];check(v>=36&&v<44,"center colour");
        check(part(j)==int(v==39||v==40||v==42||v==43),"center palette");
        code=(code<<2)|digit[v-36];
    }
    return code;
}
using Posting=vector<pair<U,U>>;
struct Fast : Order {
    U side;
    array<Posting,Tt> leftPost,rightPost;
    Fast(Side& l,Side& r,const State& target,U s):Order(l,r,target),side(s){
        vector<State> li,ri,lti,rti;
        for(auto& p:l.core)li.push_back(many::inverse(p));
        for(auto& p:r.core)ri.push_back(many::inverse(p));
        for(auto& p:l.trit)lti.push_back(many::inverse(p));
        for(auto& p:r.trit)rti.push_back(many::inverse(p));
        for(U t=0;t<Tt;t++){
            auto& lp=leftPost[t];auto& rp=rightPost[t];lp.reserve(Cc);rp.reserve(Cc);
            for(U c=0;c<Cc;c++){
                State a=mul(target,mul(rti[t],li[c]));
                State b=mul(target,mul(ri[c],lti[t]));
                lp.emplace_back(palette(a,1-side),c);
                rp.emplace_back(palette(b,side),c);
            }
            sort(lp.begin(),lp.end());sort(rp.begin(),rp.end());
        }
    }
    void fast(const State& x,U frame,const string& w,Pair p,
              const vector<Corner>& sorted,const unordered_map<L,U>& rank){
        edgeHits++;
        auto range=[](const Posting& a,U key){
            return make_pair(lower_bound(a.begin(),a.end(),make_pair(key,U(0))),
                             upper_bound(a.begin(),a.end(),make_pair(key,UINT_MAX)));
        };
        auto lr=range(leftPost[p.r],palette(x,1-side));
        if(lr.first==lr.second)return;
        leftHits++;
        auto rr=range(rightPost[p.l],palette(x,side));
        if(rr.first==rr.second)return;
        bothHits++;
        for(auto i=lr.first;i!=lr.second;++i)for(auto j=rr.first;j!=rr.second;++j){
            U c=i->second,d=j->second;
            U cost=w.size()+l.dist[c*Tt+p.l]+r.dist[d*Tt+p.r];
            if(cost>23)continue;
            State y=mul(mul(mul(mul(x,l.core[c]),l.trit[p.l]),r.core[d]),r.trit[p.r]);
            check(equal(y.begin()+24,y.end(),target.begin()+24),"fast full body");
            U ix=rank.at(cornerCode(y));check(equal(sorted[ix].begin(),sorted[ix].end(),y.begin()),"fast corner");
            paid++;if(cost<best[ix].cost)best[ix]={cost,frame,c,p.l,d,p.r,w};
        }
    }
};
}

#ifndef GUIDE_LIBRARY
int main(int argc,char**argv)try{
    using namespace guide;
    check(argc==5||argc==6,"model body.hex trials output-prefix [seed]");
    threads=2;many::init(argv[1],"/dev/null",0);
    ifstream bf(argv[2]);string h;bf>>h;check(h.size()==72,"body");
    State target=solved;for(U i=0;i<36;i++)target[24+i]=stoul(h.substr(2*i,2),nullptr,16);
    U trials=stoul(argv[3]);check(trials>0&&trials<=10000000,"trial cap");
    Side a(0),b(1);
    // Check the faster posting join against the independent direct core scan.
    U controls=0;mt19937_64 rng(argc==6?stoull(argv[5]):0x46544f4755494445ULL);
    vector<Corner> sorted(corners,corners+C);sort(sorted.begin(),sorted.end());
    unordered_map<L,U> rank;for(U i=0;i<C;i++)check(rank.emplace(cornerCode(sorted[i]),i).second,"rank");
    Fast ab(a,b,target,0),ba(b,a,target,1);Fast* fast[]={&ab,&ba};
    for(U s=0;s<2;s++)for(U n=0;n<32;n++){
        Fast& f=*fast[s];Order slow(f.l,f.r,target);
        U cl=rng()%Cc,tl=rng()%Tt,cr=rng()%Cc,tr=rng()%Tt;
        State tail=mul(mul(mul(f.l.core[cl],f.l.trit[tl]),f.r.core[cr]),f.r.trit[tr]);
        State x=mul(target,many::inverse(tail));
        auto p=f.byEdge.find(bytes(x,24,12));check(p!=f.byEdge.end(),"planted edge");
        f.best.assign(Cc,Cert{});f.fast(x,0,"",p->second,sorted,rank);
        slow.consider(x,0,"",p->second,sorted,rank);
        for(U i=0;i<Cc;i++)check(f.best[i].cost==slow.best[i].cost,"posting control");
        controls++;
    }
    Bridge bridge(ab,ba);
    cerr<<"{\"event\":\"setup\",\"controls\":"<<controls<<",\"bridge_hist\":[";
    for(U i=0;i<=DEP;i++)cerr<<(i?",":"")<<bridge.hist[i];
    cerr<<"],\"elapsed_s\":"<<seconds()<<"}\n";
    bool allowed[16][16];vector<U> next[16];
    for(U i=0;i<16;i++)for(U j=0;j<16;j++){
        allowed[i][j]=i%8!=j%8&&(i%8<j%8||mul(moves[i],moves[j])!=mul(moves[j],moves[i]));
        if(allowed[i][j])next[i].push_back(j);
    }
    const string hex="0123456789abcdef";
    for(U n:{5U,7U,9U,11U}){
        array<L,DEP+1> hit{};
        for(auto f:fast)f->best.assign(Cc,Cert{}),f->edgeHits=f->leftHits=f->bothHits=f->paid=0;
        for(U trial=0;trial<trials;trial++){
            U frame=rng()%12,m=rng()%16;array<U,11> word{};word[0]=m;
            Edge12 e=edgeOfState(mul(solved,rot[frame]));
            for(U j=0;j<n;j++){
                if(j){auto& v=next[m];m=v[rng()%v.size()];word[j]=m;}
                e=edgeMove(e,m);
            }
            string tail=bridge.path(e);if(tail=="#")continue;
            hit[tail.size()]++;
            for(char z:tail)e=edgeMove(e,hex.find(z));
            bool any=false;string ek;for(B v:e)ek+=char(v+24);
            for(auto f:fast)if(f->byEdge.count(ek))any=true;
            check(any,"bridge terminal");
            State x=mul(solved,rot[frame]);string w;
            for(U j=0;j<n;j++){x=mul(x,moves[word[j]]);w+=hex[word[j]];}
            for(char z:tail){U v=hex.find(z);x=mul(x,moves[v]);w+=z;}
            for(auto f:fast){
                auto p=f->byEdge.find(bytes(x,24,12));
                if(p!=f->byEdge.end())f->fast(x,frame,w,p->second,sorted,rank);
            }
        }
        for(U s=0;s<2;s++){
            Fast& f=*fast[s];
            for(U d=0;d<=DEP;d++)cerr<<"{\"event\":\"bridge\",\"base\":"<<n<<",\"length\":"<<d<<",\"count\":"<<hit[d]<<"}\n";
            string stem=string(argv[4])+"-n"+to_string(n)+"-o"+to_string(s);
            ofstream out(stem+".tsv");U count=0;
            for(U ix=0;ix<Cc;ix++)if(f.best[ix].cost<=23){
                auto v=f.best[ix];string l=f.l.path(v.cl,v.tl),r=f.r.path(v.cr,v.tr);
                check(v.opening.size()+l.size()+r.size()==v.cost,"guided price");
                out<<ix<<"\t"<<v.cost<<"\t"<<v.frame<<"\t"<<v.opening<<"\t"
                   <<(l.empty()?"-":l)<<"\t"<<(r.empty()?"-":r)<<"\n";count++;
            }
            cerr<<"{\"event\":\"order\",\"base\":"<<n<<",\"order\":"<<s
                <<",\"trials\":"<<trials<<",\"edge_hits\":"<<f.edgeHits
                <<",\"left_center_hits\":"<<f.leftHits<<",\"both_center_hits\":"<<f.bothHits
                <<",\"paid_representations\":"<<f.paid<<",\"distinct_corners\":"<<count
                <<",\"elapsed_s\":"<<seconds()<<"}\n";
        }
        check(seconds()<900,"guided time limit");
    }
    rusage usage{};check(getrusage(RUSAGE_SELF,&usage)==0,"usage");
    cerr<<"{\"event\":\"memory\",\"maxrss_native\":"<<usage.ru_maxrss<<"}\n";
}catch(const exception& e){cerr<<e.what()<<"\n";return 1;}

#endif // GUIDE_LIBRARY
