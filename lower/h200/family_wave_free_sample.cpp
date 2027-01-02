// Extract one actual solution for each of the 15,400 B partitions.
// Direct site permutations, retaining paths only for the requested samples.
#define FAMILY_WAVE_COLOUR_AUDIT_LIBRARY
#include "family_wave_colour_audit.cpp"
#include <unordered_map>
#include <map>
namespace {
using L=uint64_t;using U=uint32_t;
constexpr B paletteA[4]={36,37,38,41},paletteB[4]={39,40,42,43};
bool onA(int i){
    B c=a.goals[0][i];
    return find(begin(paletteA),end(paletteA),c)!=end(paletteA);
}
L key(const Site& x,bool takeA){
    L r=0;
    for(int i=36;i<60;i++)if(onA(i)==takeA)r=r*8+x[i]-36;
    return r;
}
struct Start{Site undo;L token;uint16_t g,h;};
}
int main(int argc,char** argv)try{
    require(argc==5);
    setup(argv[1],argv[2]);
    ifstream panel(argv[3]),left(string(argv[4])+".left",ios::binary),right(string(argv[4])+".right",ios::binary);
    string s;require(left&&right&&bool(panel>>s));Site items[K];variants(s,items);
    unordered_map<L,vector<Start>> groups[2];Site ic[K];
    for(int g=0;g<K;g++)ic[g]=inv(col[g]);
    while(left.peek()!=EOF){
        L token;uint16_t g,h;load(left,token);load(left,g);load(left,h);
        int n=token>>60;require(g<K&&h<K&&n<=10);
        Site w=rot[frame(token,n)];
        for(int i=n-1;i>=0;i--)w=applyMove(w,a.moves[(token>>(4*i))&15]);
        Site v=applyMove(applyMove(inv(actions[h]),w),applyMove(inv(pos[h]),pos[g]));
        Site y=applyMove(col[g],applyMove(items[0],v));
        bool takeA=onA(v[36]);
        groups[takeA][key(y,takeA)].push_back({inv(v),token,g,h});
    }
    map<Row<24>,int> ids;
    for(int c=0;c<C;c++)ids[corners[c]]=c;
    map<array<B,12>,Hit> answers;L visits=0;
    while(answers.size()<15400&&right.peek()!=EOF){
        L token;load(right,token);int n=token>>60;require(n<=13);
        auto r=a.goals[frame(token,n)];
        for(int i=n-1;i>=0;i--)r=applyMove(r,a.moves[(token>>(4*i))&15]);
        visits++;
        for(int d=0;d<2;d++){
            auto it=groups[d].find(key(r,d));if(it==groups[d].end())continue;
            for(auto& p:it->second){
                Site x=applyMove(ic[p.g],applyMove(r,p.undo));
                array<B,12> labels{};int j=0,seen=0;
                for(int i=36;i<60;i++)if(!onA(i)){
                    B c=x[i];
                    int q=find(begin(paletteB),end(paletteB),c)-begin(paletteB);
                    if(q>=4||q>seen)break;
                    if(q==seen)seen++;
                    labels[j++]=c;
                }
                if(j!=12||answers.count(labels))continue;
                require(seen==4);
                for(int i=24;i<60;i++)if(i<36||onA(i))require(x[i]==items[0][i]);
                Row<24> row;copy_n(x.begin(),24,row.begin());
                Hit t{p.token,token,U(ids.at(row)),p.g,p.h};
                replay(t,x);answers.emplace(labels,t);
            }
        }
    }
    cerr<<"right factors visited "<<visits<<" samples "<<answers.size()<<endl;
    require(answers.size()==15400);
    int j=0;
    for(auto& pair:answers){
        Hit t=pair.second;
        cout<<"hit "<<j++<<" "<<t.key<<" "<<t.left<<" "<<t.right<<" "<<t.g<<" "<<t.h<<"\n";
    }
    require(cout.flush().good());
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
