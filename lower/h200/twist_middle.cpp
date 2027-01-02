// Count ambiguous faces on edge classes and normal words. No puzzle search.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <unordered_map>
#include <vector>
using namespace std;
using Row=array<int,12>;
using L=uint64_t;
struct Action {Row pos,label[12];array<int,16> turn;};
struct Transition {int to,action;};
vector<array<Transition,16>> trans;
vector<Row> reps;
unordered_map<L,int> indexof;
Action G[48];
Row moves[16];
int opposite[8],axis[8];
int keep[9];
int ties[9];
L mass[9];
L code(const Row& x){
    L v=0;
    for(int a:x)v=(v<<4)|a;
    return v;
}
pair<Row,int> canonical(const Row& x){
    Row best{}; best[0]=99;
    int who=-1;
    for(int g=0;g<48;g++){
        auto& p=G[g].pos; auto& c=G[g].label[x[p[0]]];
        for(int j=0;j<12;j++){
            int v=c[x[p[j]]];
            if(v>best[j])break;
            if(v<best[j]){
                who=g;
                for(;j<12;j++)best[j]=c[x[p[j]]];
                break;
            }
        }
    }
    return {best,who};
}
int ambiguity(const Row& x){
    // Each of 48 site maps takes exactly one unoriented face to zero.
    // Only use the 9 unchanged edge labels, normalizing the first to 0.
    L low[16]; fill(low,low+16,~L(0));
    for(auto& g:G){
        int m=find(g.turn.begin(),g.turn.end(),0)-g.turn.begin();
        auto& c=g.label[x[g.pos[keep[0]]]];
        L key=0;
        for(int j:keep)key=(key<<4)|c[x[g.pos[j]]];
        low[m]=min(low[m],key);
    }
    int k=0;
    for(int m=0;m<8;m++)k+=(low[m]==low[m+8]);
    return k;
}
void add(const Row& e,int h){
    indexof.emplace(code(e),reps.size());
    reps.push_back(e);
    int a=ambiguity(e);
    ties[a]++;mass[a]+=576/h;
}
void build(){
    trans.resize(reps.size());
    for(int i=0;i<(int)reps.size();i++){
        for(int m=0;m<16;m++){
            Row x;
            for(int j=0;j<12;j++) x[j]=reps[i][moves[m][j]];
            auto [y,g]=canonical(x);
            trans[i][m]={indexof.at(code(y)),g};
        }
    }
}
// Each maximal run on a pair of opposite faces has weight one or two.
// Between successive runs the axis must change. Face-order normalization
// is automatic for runs of two. The DP state forbids the preceding axis.
using Values=array<L,5>;
L count(bool all){
    vector<Values> tab[3];
    for(auto& t:tab)t.resize(reps.size());
    for(int i=0;i<(int)reps.size();i++)tab[0][i].fill(all?1:ambiguity(reps[i]));
    for(int d=1;d<=11;d++){
        auto &out=tab[d%3],&single=tab[(d+2)%3],&dbl=tab[(d+1)%3];
        for(int i=0;i<(int)reps.size();i++){
            Values v{};
            for(int j=0;j<16;j++){
                int f=j%8;
                auto [y,g]=trans[i][j];
                auto &r=G[g].turn;
                v[axis[f]]+=single[y][axis[r[j]%8]];
                if(d<2||f>opposite[f])continue;
                for(int k=opposite[f];k<16;k+=8){
                    int b=r[k];
                    auto [z,h]=trans[y][b];
                    v[axis[f]]+=dbl[z][axis[G[h].turn[b]%8]];
                }
            }
            L total=v[0]+v[1]+v[2]+v[3];
            for(int k=0;k<5;k++)out[i][k]=total-v[k];
        }
        if(!all&&d<=4)cout<<"short "<<d<<' '<<out[0][4]<<'\n';
    }
    return tab[11%3][0][4];
}
int main(){
    for(auto& g:G){
        for(auto& a:g.pos)cin>>a;
        for(auto& t:g.label)for(auto& a:t)cin>>a;
        for(auto& a:g.turn)cin>>a;
    }
    for(auto& r:moves)for(auto& a:r)cin>>a;
    for(auto& a:opposite)cin>>a;
    for(auto& a:axis)cin>>a;
    for(auto& a:keep)cin>>a;
    string s; int h;
    indexof.reserve(500000);
    while(cin>>s>>h){
        Row e;
        for(int i=0;i<12;i++)e[i]=int(string("0123456789ab").find(s.at(i)));
        add(e,h);
    }
    if(reps.size()!=416888||code(reps[0])!=0x123456789abULL)abort();
    build();
    for(int a=0;a<=8;a++)cout<<a<<' '<<ties[a]<<' '<<mass[a]<<'\n';
    auto n=count(true),t=count(false);
    cout<<n<<' '<<t<<endl;
}
