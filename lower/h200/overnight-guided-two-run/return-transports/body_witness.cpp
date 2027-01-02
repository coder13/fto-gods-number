// Recover physical witnesses for sampled edge-and-palette projection heads.
// This independently builds a forward word index and tests inverse suffixes.
#define GUIDE_LIBRARY
#include "../guided.cpp"
namespace witness {
using namespace guide;
struct Word {U bits,frame,len;};
struct Tail {array<B,12> edge,center;U bits,len;};
array<U,12> sites;
array<int,60> siteId,colour;
U centerCode(const State& x){
    U c=0;for(U j=0;j<12;j++){int v=colour[x[sites[j]]];check(v>=0,"center");c|=U(v)<<(2*j);}return c;
}
L key(U c,U e){return (L(c)<<28)|e;}
void prefixes(const State& x,U frame,U bits,U d,unordered_map<L,Word>& index){
    L k=key(centerCode(x),rankEdge(edgeOfState(x)));
    auto [it,fresh]=index.emplace(k,Word{bits,frame,d});
    if(!fresh&&d<it->second.len)it->second={bits,frame,d};
    if(d<5)for(U m=0;m<16;m++)prefixes(mul(x,moves[m]),frame,bits|(m<<(4*d)),d+1,index);
}
void suffixes(const State& x,U bits,U d,vector<Tail>& out){
    Tail t{};t.bits=bits;t.len=d;
    for(U j=0;j<12;j++){
        int e=int(x[24+j])-24,c=siteId[x[sites[j]]];
        check(e>=0&&e<12&&c>=0&&c<12,"suffix support");
        t.edge[j]=e;t.center[j]=c;
    }
    out.push_back(t);
    if(d<5)for(U m=0;m<16;m++)suffixes(mul(x,moves[m]),bits|(m<<(4*d)),d+1,out);
}
int run(int argc,char**argv){
    check(argc==5,"model named-palettes.bin targets.tsv witnesses.tsv");
    threads=2;many::init(argv[1],"/dev/null",0);
    siteId.fill(-1);colour.fill(-1);U n=0;
    for(U f:faces[1])for(U j=36+3*f;j<39+3*f;j++){sites[n]=j;siteId[j]=n++;}
    check(n==12,"sites");colour[39]=0;colour[40]=1;colour[42]=2;colour[43]=3;
    ifstream pf(argv[2],ios::binary);array<U,24> pal{};
    for(U i=0;i<24;i++)for(U j=0;j<12;j++){
        int c=pf.get();check(c>=0&&c<60&&colour[c]>=0,"palette");pal[i]|=U(colour[c])<<(2*j);
    }
    unordered_map<L,Word> index;index.reserve(4000000);
    for(U f=0;f<12;f++)prefixes(mul(solved,rot[f]),f,0,0,index);
    vector<Tail> tails;suffixes(moves[16],0,0,tails);
    stable_sort(tails.begin(),tails.end(),[](const Tail&a,const Tail&b){return a.len<b.len;});
    ifstream in(argv[3]);ofstream out(argv[4]);check(bool(in)&&bool(out),"files");
    U s,r,d,found=0;
    while(in>>s>>r>>d){
        check(s<24&&r<E&&d<=10,"target");Edge12 target=unrank(r);bool ok=false;
        for(auto& t:tails){
            if(t.len>d)break;
            Edge12 e;U c=0;
            for(U j=0;j<12;j++){
                e[t.edge[j]]=target[j];
                c|=((pal[s]>>(2*j))&3)<<(2*t.center[j]);
            }
            auto it=index.find(key(c,rankEdge(e)));if(it==index.end())continue;
            Word w=it->second;if(w.len+t.len>d)continue;
            check(w.len+t.len==d,"shorter witness than stored minimum");
            const char* h="0123456789abcdef";out<<s<<"\t"<<r<<"\t"<<d<<"\t"<<w.frame<<"\t";
            for(U j=0;j<w.len;j++)out<<h[(w.bits>>(4*j))&15];
            for(U j=0;j<t.len;j++)out<<h[(t.bits>>(4*j))&15];
            out<<"\n";ok=true;found++;break;
        }
        check(ok,"no witness");
    }
    check(bool(out)&&found>0,"output");
    cerr<<"{\"witnesses\":"<<found<<",\"prefix_keys\":"<<index.size()
        <<",\"suffix_words\":"<<tails.size()<<",\"elapsed_s\":"<<seconds()<<"}\n";
    return 0;
}
}
int main(int argc,char**argv)try{return witness::run(argc,argv);}
catch(const exception& e){cerr<<e.what()<<"\n";return 1;}
