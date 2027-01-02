// Costed closure of up to three frozen edge-kernel words at the solved palette.
// All paths preserve the edge and one center palette. No new edge search.
#define GUIDE_LIBRARY
#include "../guided.cpp"
#include <unordered_set>
namespace kernel3 {
using namespace guide;
constexpr U P=369600,C=11520;
struct Gen{
    U cost;string word;State p;
    array<array<U,256>,3> lut{};
    vector<uint16_t> corner;
    U color(U x)const{return lut[0][x&255]|lut[1][(x>>8)&255]|lut[2][x>>16];}
};
struct Search{
    vector<U> ranks;vector<Gen> gen;vector<B> packed;
    array<U,12> fixed,free;array<int,60> digit;
    array<L,4> hist{};U initialCorner,initialColor;L candidates=0;
    Search():ranks(1<<24,UINT_MAX),packed((L(P)*C+3)/4,0){
        U i=0,j=0;for(U f:faces[1])for(U v=36+3*f;v<39+3*f;v++)fixed[i++]=v;
        for(U f:faces[0])for(U v=36+3*f;v<39+3*f;v++)free[j++]=v;
        digit.fill(-1);digit[36]=0;digit[37]=1;digit[38]=2;digit[41]=3;
        U n=0;
        for(U v=0;v<(1<<24);v++){
            U lo=v&0x555555,hi=(v>>1)&0x555555;
            if(__builtin_popcount((~lo&~hi)&0x555555)!=3||
               __builtin_popcount((lo&~hi)&0x555555)!=3||
               __builtin_popcount((~lo&hi)&0x555555)!=3||
               __builtin_popcount((lo&hi)&0x555555)!=3)continue;
            ranks[v]=n++;
        }
        check(n==P,"palette count");initialCorner=cornerId.at(cornerCode(solved));initialColor=0;
        for(U k=0;k<12;k++){check(digit[solved[free[k]]]>=0,"initial color");initialColor|=U(digit[solved[free[k]]])<<(2*k);}
        check(ranks[initialColor]<P,"initial rank");hist[0]=L(P)*C;
    }
    void load(const char* path){
        ifstream in(path);check(bool(in),"kernel file");U d;string w,h;
        while(in>>d>>w>>h){
            check(d<=6&&h.size()==120,"kernel row");State p;
            for(U j=0;j<60;j++)p[j]=stoul(h.substr(2*j,2),nullptr,16);
            for(U j=24;j<36;j++)check(p[j]==j,"edge identity");
            bool ok=true;for(U j:fixed)if(solved[p[j]]!=solved[j])ok=false;
            if(!ok)continue;
            Gen a{};a.cost=d;a.word=w;a.p=p;a.corner.resize(C);
            for(U k=0;k<12;k++){
                U src=find(free.begin(),free.end(),p[free[k]])-free.begin();
                check(src<12,"center support");
                for(U v=0;v<256;v++)a.lut[src/4][v]|=((v>>(2*(src%4)))&3)<<(2*k);
            }
            for(U c=0;c<C;c++){
                State x=solved;
                for(U k=0;k<24;k++)x[k]=corners[c][p[k]];
                U z=cornerId.at(cornerCode(x));check(z<C,"corner action");a.corner[c]=z;
            }
            gen.push_back(std::move(a));
        }
        check(!gen.empty()&&gen[0].cost==0,"identity first");
        stable_sort(gen.begin(),gen.end(),[](const Gen&a,const Gen&b){return a.cost<b.cost;});
    }
    void record(U c,U col,U cost){
        U q=ranks[col];check(q<P&&c<C&&cost<=18,"record");
        L key=L(c)*P+q;U sh=2*(key&3);
        U tier=cost<=12?3:cost<=15?2:1;
        B& b=packed[key>>2];U old=(b>>sh)&3;
        if(tier>old){b=B((b&~(3<<sh))|(tier<<sh));hist[old]--;hist[tier]++;}
    }
    void run(const char* sample){
        ofstream out(sample);check(bool(out),"samples");
        mt19937_64 rng(20270102);
        for(U a=0;a<gen.size();a++){
            auto& x=gen[a];U c1=x.corner[initialCorner],q1=x.color(initialColor);
            for(U b=0;b<gen.size();b++){
                auto& y=gen[b];U c2=y.corner[c1],q2=y.color(q1),d=x.cost+y.cost;
                for(U k=0;k<gen.size();k++){
                    auto& z=gen[k];U cost=d+z.cost;if(cost>18)continue;
                    U c3=z.corner[c2],q3=z.color(q2);record(c3,q3,cost);candidates++;
                    if((rng()&0x7ffffff)==0)
                        out<<a<<"\t"<<b<<"\t"<<k<<"\t"<<c3<<"\t"<<ranks[q3]<<"\t"<<cost<<"\n";
                }
            }
            if(seconds()>900)throw runtime_error("time cap");
        }
        array<L,4> recount{};
        for(B b:packed)for(U j=0;j<4;j++)recount[(b>>(2*j))&3]++;
        check(recount==hist,"packed histogram");
        cerr<<"{\"scope\":\"At most three frozen edge-identity, solved-palette-preserving words from solved. Relative to this single goal frame.\","
            <<"\"generators\":"<<gen.size()<<",\"raw_paths\":"<<candidates
            <<",\"hist_unseen_le18_le15_le12\":["<<hist[0]<<","<<hist[1]<<","<<hist[2]<<","<<hist[3]
            <<"],\"elapsed_s\":"<<seconds()<<"}\n";
    }
};
}
int main(int argc,char**argv)try{
    using namespace kernel3;
    check(argc==4,"model kernel.tsv samples.tsv");threads=2;many::init(argv[1],"/dev/null",0);
    Search s;s.load(argv[2]);s.run(argv[3]);
}catch(const exception& e){cerr<<e.what()<<"\n";return 1;}
