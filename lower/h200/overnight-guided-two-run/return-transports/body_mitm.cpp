// Meet in the middle on edge + one center palette. The other pieces are
// projected away. Prefix and suffix words each use the physical move metric.
#define GUIDE_LIBRARY
#include "../guided.cpp"
namespace mitm {
using namespace guide;
struct Head{Edge12 edge;B cost;};
struct Tail{Edge12 edge;array<B,12> center;B cost;};
struct Search{
    U a,b;array<U,12> sites;array<array<B,12>,16> cmove;
    array<array<array<U,256>,3>,16> clut{};
    array<vector<U>,17> next;vector<U> word;
    vector<L> keys;vector<Tail> tails;array<U,24> palette{};
    vector<U> offsets;vector<Head> heads;
    L prefixNodes=0,tailNodes=0,joins=0;
    Search(U aa,U bb,const char* p):a(aa),b(bb),offsets((1<<24)+1){
        U k=0;for(U f:faces[1])for(U j=36+3*f;j<39+3*f;j++)sites[k++]=j;
        ifstream f(p,ios::binary);check(bool(f),"palettes");
        array<int,60> digit;digit.fill(-1);digit[39]=0;digit[40]=1;digit[42]=2;digit[43]=3;
        for(U i=0;i<24;i++)for(U j=0;j<12;j++){
            int c=f.get();check(c>=0&&c<60&&digit[c]>=0,"palette color");
            palette[i]|=U(digit[c])<<(2*j);
        }
        check(f.peek()==EOF,"palette size");
        for(U m=0;m<16;m++)for(U j=0;j<12;j++){
            U src=find(sites.begin(),sites.end(),moves[m][sites[j]])-sites.begin();
            check(src<12,"center support");cmove[m][j]=src;
            for(U v=0;v<256;v++)clut[m][src/4][v]|=((v>>(2*(src%4)))&3)<<(2*j);
        }
        for(U i=0;i<16;i++)for(U j=0;j<16;j++)
            if(i%8!=j%8&&(i%8<j%8||mul(moves[i],moves[j])!=mul(moves[j],moves[i])))
                next[i].push_back(j);
        for(U i=0;i<16;i++)next[16].push_back(i);
    }
    U center(U c,U m)const{
        auto& t=clut[m];return t[0][c&255]|t[1][(c>>8)&255]|t[2][c>>16];
    }
    U initial(const State& x)const{
        array<int,60> digit;digit.fill(-1);digit[39]=0;digit[40]=1;digit[42]=2;digit[43]=3;
        U c=0;for(U j=0;j<12;j++){check(digit[x[sites[j]]]>=0,"initial center");c|=U(digit[x[sites[j]]])<<(2*j);}
        return c;
    }
    void prefix(const Edge12& e,U c,U last,U d){
        prefixNodes++;keys.push_back((L(c)<<32)|(L(rankEdge(e))<<4)|d);
        check(keys.size()<=80000000ULL,"prefix storage cap");
        if(d<a)for(U m:next[last])prefix(edgeMove(e,m),center(c,m),m,d+1);
    }
    void suffix(const Edge12& e,const array<B,12>& c,U last,U d){
        tailNodes++;tails.push_back({e,c,B(d)});check(tails.size()<=6000000,"suffix storage cap");
        if(d<b)for(U m:next[last]){
            array<B,12> z;for(U j=0;j<12;j++)z[j]=c[cmove[m][j]];
            suffix(edgeMove(e,m),z,m,d+1);
        }
    }
    void prepare(){
        for(U f=0;f<12;f++){State x=mul(solved,rot[f]);prefix(edgeOfState(x),initial(x),16,0);}
        sort(keys.begin(),keys.end());
        size_t n=0;
        for(size_t i=0;i<keys.size();){
            size_t j=i+1;while(j<keys.size()&&(keys[j]>>4)==(keys[i]>>4))j++;
            keys[n++]=keys[i];offsets[(keys[i]>>32)+1]++;i=j;
        }
        keys.resize(n);
        for(size_t i=1;i<offsets.size();i++)offsets[i]+=offsets[i-1];
        heads.reserve(n);
        for(L key:keys)heads.push_back({unrank(U((key>>4)&0xfffffff)),B(key&15)});
        keys.clear();keys.shrink_to_fit();
        Edge12 e;array<B,12> c;for(U i=0;i<12;i++)e[i]=c[i]=i;
        suffix(e,c,16,0);
        cerr<<"{\"event\":\"prepared\",\"prefix_words\":"<<prefixNodes<<",\"prefix_pairs\":"<<heads.size()
            <<",\"suffix_words\":"<<tails.size()<<",\"elapsed_s\":"<<seconds()<<"}\n";
    }
    void run(const char* outpath){
        prepare();ofstream out(outpath,ios::binary);check(bool(out),"output");
        L total=0;
        for(U s=0;s<24;s++){
            vector<B> dist(E,255);L pairs=0;
            for(auto& t:tails){
                U pre=0;
                for(U j=0;j<12;j++)pre|=((palette[s]>>(2*j))&3)<<(2*t.center[j]);
                U lo=offsets[pre],hi=offsets[pre+1];
                pairs+=hi-lo;joins+=hi-lo;check(joins<=2000000000ULL,"join work cap");
                for(U k=lo;k<hi;k++){
                    auto& h=heads[k];Edge12 e;
                    for(U j=0;j<12;j++)e[j]=h.edge[t.edge[j]];
                    U rank=rankEdge(e),cost=h.cost+t.cost;
                    if(cost<dist[rank])dist[rank]=cost;
                }
            }
            array<L,13> hist{};U count=0;
            for(B d:dist)if(d<=a+b){hist[d]++;count++;}
            total+=count;check(total<=50000000ULL,"head output cap");
            out.write((char*)&count,4);
            for(U r=0;r<E;r++)if(dist[r]<=a+b){out.write((char*)&r,4);out.put(char(dist[r]));}
            check(bool(out),"head write");
            cerr<<"{\"event\":\"slice\",\"slice\":"<<s<<",\"pairs_joined\":"<<pairs
                <<",\"edge_heads\":"<<count<<",\"min_cost_hist\":[";
            for(U d=0;d<=a+b;d++)cerr<<(d?",":"")<<hist[d];
            cerr<<"],\"elapsed_s\":"<<seconds()<<"}\n";
            check(seconds()<1200,"join time cap");
        }
        cerr<<"{\"event\":\"stop\",\"depth\":"<<a+b<<",\"total_heads\":"<<total
            <<",\"pairs_joined\":"<<joins<<",\"elapsed_s\":"<<seconds()<<"}\n";
    }
};
}
int main(int argc,char**argv)try{
    using namespace mitm;
    check(argc==6,"model palettes.bin prefix-depth suffix-depth heads.bin");
    U a=stoul(argv[3]),b=stoul(argv[4]);check(a<=6&&b<=6&&a+b<=12,"depth limits");
    threads=2;many::init(argv[1],"/dev/null",0);Search s(a,b,argv[2]);s.run(argv[5]);
}catch(const exception& e){cerr<<e.what()<<"\n";return 1;}
