// Enumerate edge + named-palette projections of short physical words from all
// goal frames. Corners and the other palette are intentionally ignored.
#define GUIDE_LIBRARY
#include "../guided.cpp"
namespace body_projection {
using namespace guide;
struct Search {
    vector<B> paletteId=vector<B>(1<<24,255);
    array<array<array<U,256>,3>,16> centerMove{};
    array<unordered_map<U,B>,24> heads;
    vector<U> next[17];U depth,frame=0;vector<U> word;
    array<L,9> nodes{};array<array<L,9>,24> hits{};
    L entries=0,sampleCount=0;ofstream samples;
    Search(const char* palettes,const char* sample,U d):depth(d),samples(sample){
        array<U,12> sites;U k=0;
        for(U f:faces[1])for(U j=36+3*f;j<39+3*f;j++)sites[k++]=j;
        array<int,60> digit;digit.fill(-1);
        digit[39]=0;digit[40]=1;digit[42]=2;digit[43]=3;
        ifstream in(palettes,ios::binary);check(bool(in)&&bool(samples),"files");
        for(U p=0;p<24;p++){
            U code=0;for(U j=0;j<12;j++){
                int c=in.get();check(c>=0&&c<60&&digit[c]>=0,"palette color");
                code|=U(digit[c])<<(2*j);
            }
            check(paletteId[code]==255,"duplicate palette");paletteId[code]=p;
        }
        check(in.peek()==EOF,"palette size");
        for(U m=0;m<16;m++)for(U j=0;j<12;j++){
            U src=find(sites.begin(),sites.end(),moves[m][sites[j]])-sites.begin();
            check(src<12,"center support");
            for(U v=0;v<256;v++)centerMove[m][src/4][v]|=((v>>(2*(src%4)))&3)<<(2*j);
        }
        for(U i=0;i<16;i++)for(U j=0;j<16;j++)
            if(i%8!=j%8&&(i%8<j%8||mul(moves[i],moves[j])!=mul(moves[j],moves[i])))
                next[i].push_back(j);
        for(U i=0;i<16;i++)next[16].push_back(i);
    }
    U center(U code,U m)const{
        auto& t=centerMove[m];return t[0][code&255]|t[1][(code>>8)&255]|t[2][code>>16];
    }
    void visit(const Edge12& e,U c,U last){
        U d=word.size();nodes[d]++;U p=paletteId[c];
        if(p<24){
            hits[p][d]++;U rank=rankEdge(e);auto [it,fresh]=heads[p].emplace(rank,B(d));
            if(fresh){entries++;check(entries<5000000,"head storage cap");}
            else if(d<it->second)it->second=d;
            if(sampleCount<64&&hits[p][d]%65537==1){
                samples<<p<<"\t"<<frame<<"\t"<<d<<"\t";
                const char* h="0123456789abcdef";for(U m:word)samples<<h[m];
                if(word.empty())samples<<"-";
                samples<<"\t";for(B v:e)samples<<h[v];samples<<"\n";sampleCount++;
            }
        }
        if(d==depth)return;
        for(U m:next[last]){
            word.push_back(m);visit(edgeMove(e,m),center(c,m),m);word.pop_back();
        }
    }
    U initial(const State& x)const{
        array<int,60> digit;digit.fill(-1);digit[39]=0;digit[40]=1;digit[42]=2;digit[43]=3;
        U code=0,k=0;for(U f:faces[1])for(U j=36+3*f;j<39+3*f;j++){
            check(digit[x[j]]>=0,"frame palette");code|=U(digit[x[j]])<<(2*k++);
        }
        return code;
    }
    void run(const char* outpath){
        for(frame=0;frame<12;frame++){
            State x=mul(solved,rot[frame]);visit(edgeOfState(x),initial(x),16);
            cerr<<"{\"event\":\"frame\",\"frame\":"<<frame<<",\"entries\":"<<entries<<",\"elapsed_s\":"<<seconds()<<"}\n";
            check(seconds()<1200,"body projection time cap");
        }
        ofstream out(outpath,ios::binary);check(bool(out),"heads output");
        cerr<<"{\"event\":\"stop\",\"depth\":"<<depth<<",\"entries\":"<<entries<<",\"nodes\":[";
        for(U d=0;d<=depth;d++)cerr<<(d?",":"")<<nodes[d];
        cerr<<"],\"slices\":[";
        for(U p=0;p<24;p++){
            U n=heads[p].size();out.write((char*)&n,sizeof(n));array<L,9> hist{};
            for(auto [rank,cost]:heads[p]){out.write((char*)&rank,sizeof(rank));out.put(char(cost));hist[cost]++;}
            cerr<<(p?",":"")<<"{\"slice\":"<<p<<",\"edge_heads\":"<<n<<",\"min_cost_hist\":[";
            for(U d=0;d<=depth;d++)cerr<<(d?",":"")<<hist[d];
            cerr<<"],\"word_hits\":[";
            for(U d=0;d<=depth;d++)cerr<<(d?",":"")<<hits[p][d];cerr<<"]}";
        }
        check(bool(out)&&bool(samples),"write");cerr<<"],\"elapsed_s\":"<<seconds()<<"}\n";
    }
};
}
int main(int argc,char**argv)try{
    using namespace body_projection;
    check(argc==6,"model named-palettes.bin depth heads.bin samples.tsv");
    U d=stoul(argv[3]);check(d<=8,"depth cap");threads=2;many::init(argv[1],"/dev/null",0);
    Search s(argv[2],argv[5],d);s.run(argv[4]);
}catch(const exception& e){cerr<<e.what()<<"\n";return 1;}
