// One round of costed same-bucket transport from a sparse ≤19 source ledger.
// Depth-6 routes only claim ≤23, because the source ledger stops at ≤17.
#define BATCH_LIBRARY
#include "../batch_edge.cpp"
#include <map>
namespace ret {
using namespace batch;
constexpr U P=369600,N=U(TOTAL),ROW=Cc/4;
struct Cell{U index;B tier;};
struct Action{U depth,sym;string word;State pos,col;};
string unhex(string h){
    check(h.size()%2==0,"hex");string r;
    for(U i=0;i<h.size();i+=2)r+=char(stoul(h.substr(i,2),nullptr,16));return r;
}
vector<Cell> sparse(const char* path){
    gzFile f=gzopen(path,"rb");check(f!=nullptr,"source open");
    vector<Cell> out;vector<B> buf(1<<20);L at=0;
    for(;;){
        int n=gzread(f,buf.data(),buf.size());check(n>=0,"source read");if(!n)break;
        for(int i=0;i<n;i++)for(U j=0;j<4;j++){
            U tier=(buf[i]>>(2*j))&3;if(tier)out.push_back({U(4*(at+i)+j),B(tier)});
        }
        at+=n;
    }
    check(gzclose(f)==Z_OK&&at*4==TOTAL,"source size");return out;
}
vector<Action> actions(const char* path){
    ifstream in(path);check(bool(in),"actions open");
    map<string,Action> unique;U d,id;string w,p,c;
    while(in>>d>>id>>w>>p>>c){
        check(d<=6,"action depth");
        string pp=unhex(p),cc=unhex(c);check(pp.size()==60&&cc.size()==60,"action size");
        Action a{d,id,w};copy(pp.begin(),pp.end(),a.pos.begin());copy(cc.begin(),cc.end(),a.col.begin());
        string key=pp.substr(0,24);
        for(U f:faces[0])key+=pp.substr(36+3*f,3);
        key+=cc.substr(0,24)+cc.substr(36,8);
        auto it=unique.find(key);
        if(it==unique.end()||d<it->second.depth)unique[key]=a;
    }
    vector<Action> out;for(auto& p:unique)out.push_back(p.second);
    sort(out.begin(),out.end(),[](const Action&a,const Action&b){return a.depth<b.depth;});
    check(out.size()==1201,"action census");for(auto& a:out)check(a.depth==0||a.depth==4||a.depth==5||a.depth==6,"minimum depth");return out;
}
struct Maps {
    vector<U> rank,codes;vector<Corner> corners;unordered_map<L,U> cornerRank;
    array<U,12> sites;array<int,60> digit;array<U,4> colors{36,37,38,41};
    Maps():rank(1<<24,UINT_MAX){
        digit.fill(-1);for(U i=0;i<4;i++)digit[colors[i]]=i;
        U k=0;for(U f:faces[0])for(U j=36+3*f;j<39+3*f;j++)sites[k++]=j;
        for(U v=0;v<(1<<24);v++){
            U lo=v&0x555555,hi=(v>>1)&0x555555;
            if(__builtin_popcount((~lo&~hi)&0x555555)!=3||
               __builtin_popcount((lo&~hi)&0x555555)!=3||
               __builtin_popcount((~lo&hi)&0x555555)!=3||
               __builtin_popcount((lo&hi)&0x555555)!=3)continue;
            rank[v]=codes.size();codes.push_back(v);
        }
        check(codes.size()==P,"palettes");
        corners.assign(::corners,::corners+Cc);sort(corners.begin(),corners.end());
        for(U i=0;i<Cc;i++)check(cornerRank.emplace(cornerCode(corners[i]),i).second,"corner rank");
    }
    void build(const Action& a,array<array<U,256>,3>& lut,vector<U>& cm){
        lut={};cm.resize(Cc);
        for(U k=0;k<12;k++){
            U src=find(sites.begin(),sites.end(),a.pos[sites[k]])-sites.begin();check(src<12,"palette support");
            for(U v=0;v<256;v++){
                int dest=digit[a.col[colors[(v>>(2*(src%4)))&3]]];check(dest>=0,"color support");
                lut[src/4][v]|=U(dest)<<(2*k);
            }
        }
        for(U c=0;c<Cc;c++){
            State y=solved;
            for(U j=0;j<24;j++){check(a.pos[j]<24,"corner support");y[j]=a.col[corners[c][a.pos[j]]];}
            auto it=cornerRank.find(cornerCode(y));check(it!=cornerRank.end(),"corner image");
            check(equal(corners[it->second].begin(),corners[it->second].end(),y.begin()),"corner equality");
            cm[c]=it->second;
        }
    }
};
int run(int argc,char**argv){
    check(argc==7,"model actions.tsv cheap.ledger.gz baseline.ledger.gz source-samples.tsv samples-out.tsv");
    threads=2;many::init(argv[1],"/dev/null",0);
    auto src=sparse(argv[3]);auto acts=actions(argv[2]);Maps maps;
    L eligible=0;for(auto s:src)if(s.tier==3)eligible++;
    L bound=0;for(auto& a:acts)if(a.depth==4)bound+=src.size();else if(a.depth==5)bound+=count_if(src.begin(),src.end(),[](Cell c){return c.tier>=2;});else if(a.depth==6)bound+=eligible;
    check(bound<50000000,"transport size cap");
    vector<L> out;out.reserve(bound);ofstream samples(argv[6]);U sampled=0;
    unordered_map<U,U> sampleCost;{
        ifstream f(argv[5]);check(bool(f),"sample input");
        U frame,ix,cost,side;string w,l,r,state;
        while(f>>frame>>w>>l>>r>>state>>ix>>cost>>side){
            auto it=sampleCost.find(ix);
            if(it==sampleCost.end()||cost<it->second)sampleCost[ix]=cost;
        }
    }
    vector<U> cm;array<array<U,256>,3> lut;
    for(U ai=0;ai<acts.size();ai++){
        auto& a=acts[ai];if(!a.depth)continue;
        maps.build(a,lut,cm);
        for(auto s:src){
            if(a.depth==6&&s.tier!=3)continue;
            if(a.depth==5&&s.tier<2)continue;
            U q=s.index/Cc,c=s.index%Cc,code=maps.codes[q];
            U v=lut[0][code&255]|lut[1][(code>>8)&255]|lut[2][code>>16];
            U dest=maps.rank[v];check(dest<P,"palette image");
            U ix=dest*Cc+cm[c],tier=a.depth==4?s.tier:a.depth==5?s.tier-1:1;
            out.push_back((L(ix)<<2)|tier);
            auto sc=sampleCost.find(s.index);
            if(sampled<64&&((ai%17)==0)&&sc!=sampleCost.end()&&sc->second+a.depth<=23){
                U sampleTier=sc->second+a.depth<=21?3:sc->second+a.depth==22?2:1;
                samples<<s.index<<"\t"<<ix<<"\t"<<sampleTier<<"\t"<<a.sym<<"\t"<<a.word<<"\t";
                const char* h="0123456789abcdef";for(B b:a.pos)samples<<h[b>>4]<<h[b&15];
                samples<<"\t";for(B b:a.col)samples<<h[b>>4]<<h[b&15];samples<<"\n";sampled++;
            }
        }
    }
    check(out.size()==bound,"raw count");sort(out.begin(),out.end());
    size_t n=0;for(size_t i=0;i<out.size();){
        size_t j=i+1;while(j<out.size()&&(out[j]>>2)==(out[i]>>2))j++;
        out[n++]=out[j-1];i=j;
    }
    out.resize(n);
    gzFile base=gzopen(argv[4],"rb");check(base!=nullptr,"baseline open");
    vector<B> buf(1<<20);L off=0;size_t k=0;array<L,4> add{},improved{};
    array<U,4> hist[256]{};for(U v=0;v<256;v++)for(U j=0;j<4;j++)hist[v][(v>>(2*j))&3]++;
    array<L,4> baseHist{},unionHist{};
    vector<U> before(P),after(P);U holeTier=0;constexpr L hole=L(312929)*Cc;
    for(;;){
        int size=gzread(base,buf.data(),buf.size());check(size>=0,"baseline read");if(!size)break;
        for(int i=0;i<size;i++){
            for(U z=0;z<4;z++)baseHist[z]+=hist[buf[i]][z];
            before[(off+i)/ROW]+=4-hist[buf[i]][0];
        }
        L end=(off+size)*4;
        while(k<out.size()&&(out[k]>>2)<end){
            U ix=out[k]>>2,tier=out[k]&3;check(ix>=off*4,"sorted");
            B v=buf[ix/4-off];U old=(v>>(2*(ix&3)))&3;
            for(U t=1;t<=tier;t++)if(old<t){improved[t]++;add[t]++;}
            U shift=2*(ix&3);buf[ix/4-off]=B((v&~(3<<shift))|(max(old,tier)<<shift));k++;
        }
        for(int i=0;i<size;i++){
            for(U z=0;z<4;z++)unionHist[z]+=hist[buf[i]][z];
            after[(off+i)/ROW]+=4-hist[buf[i]][0];
            if(hole/4==off+i)holeTier=(buf[i]>>(2*(hole&3)))&3;
        }
        off+=size;
    }
    check(gzclose(base)==Z_OK&&off*4==TOTAL&&k==out.size(),"baseline size");
    check(add[1]==baseHist[0]-unionHist[0]&&add[2]==unionHist[2]+unionHist[3]-baseHist[2]-baseHist[3]
        &&add[3]==unionHist[3]-baseHist[3],"threshold deltas");
    cerr<<"{\"source_cells\":"<<src.size()<<",\"source_le17\":"<<eligible
        <<",\"actions\":"<<acts.size()<<",\"raw_transports\":"<<bound
        <<",\"distinct_transported_cells\":"<<out.size()<<",\"sample_rows\":"<<sampled
        <<",\"base_hist\":[";for(U i=0;i<4;i++)cerr<<(i?",":"")<<baseHist[i];
    cerr<<"],\"union_hist\":[";for(U i=0;i<4;i++)cerr<<(i?",":"")<<unionHist[i];
    cerr<<"],\"new_le23\":"<<add[1]<<",\"new_le22\":"<<add[2]<<",\"new_le21\":"<<add[3];
    U worst=min_element(after.begin(),after.end())-after.begin();
    U full=count(after.begin(),after.end(),Cc);
    vector<U> sorted=after;sort(sorted.begin(),sorted.end());
    cerr<<",\"palette23\":{\"worst_index\":"<<worst
        <<",\"worst_before\":"<<before[worst]<<",\"worst_after\":"<<after[worst]
        <<",\"median\":"<<sorted[(P-1)/2]<<",\"max\":"<<sorted.back()
        <<",\"full\":"<<full<<",\"selected_hole_tier\":"<<holeTier<<"}"
        <<",\"elapsed_s\":"<<seconds()<<"}\n";
    return 0;
}
}
int main(int argc,char**argv)try{return ret::run(argc,argv);}
catch(const exception& e){cerr<<e.what()<<"\n";return 1;}
