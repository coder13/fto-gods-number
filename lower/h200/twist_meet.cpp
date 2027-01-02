#include <array>
#include <vector>
#include <iostream>
#include <cstdint>
#include <cstdlib>
using namespace std;
using Row=array<uint8_t,60>;
struct Pair{Row z,c;};
struct Entry{uint64_t h; unsigned code; int next;};
int N,tail;
int pivot,rename_move[16],ok[256];
vector<int> head;
int bridge[12],depth_limit=6,firstmask=1;
Row perm[16],solved,q;
vector<Pair> choices;
vector<Entry> table;
uint64_t matches=0;
Row readrow(){
    Row r;
    for(auto& x:r){int k; if(!(cin>>k) || k<0 || k>=60)abort(); x=k;}
    return r;
}
// Hash collisions merely add candidates. Every match is checked on 60 sites.
uint64_t key(const Row& x,const Row& g){
    Row inv;
    for(int i=0;i<36;i++)inv[x[i]]=i;
    uint64_t h=0;
    for(int i=0;i<24;i+=4) h=(h<<5)+inv[g[x[i]]];
    for(int i=24;i<36;i++) h=h*31+inv[g[x[i]]];
    h^=h>>31; h*=0x9e3779b97f4a7c15ULL; return h^(h>>32);
}
void check(const Row& a,const Row& c,unsigned acode,int depth,unsigned bcode){
    int word[12];
    for(int i=0;i<depth;i++)word[i]=(acode>>(4*i))&15;
    for(int i=0;i<tail;i++)word[depth+i]=((bcode>>(4*(tail-1-i)))&15)^8;
    Row r=a;
    for(int j=depth;j<depth+tail;j++){
        Row y;
        for(int i=0;i<60;i++)y[i]=r[perm[word[j]][i]];
        r=y;
    }
    for(int i=0;i<60;i++)if(solved[r[q[i]]]!=c[solved[r[i]]])return;
    cout<<hex;
    for(int j=0;j<depth+tail;j++)cout<<word[j];
    for(int j=0;j<pivot;j++)cout<<bridge[j];
    for(int j=depth+tail-1;j>=0;j--)cout<<(rename_move[word[j]]^8);
    cout<<endl;
    exit(0);
}
// Store B^{-1} by enumerating normal words of depth 5 or 6. Their inverses
// need not themselves obey the same order for opposite commuting faces.
void walk(const Row& x,int last,unsigned code,int d,bool suffix){
    if(suffix && d==tail){
        auto h=key(x,q);
        int& top=head[h&(N-1)];
        table.push_back({h,code,top});
        top=int(table.size())-1;
        return;
    }
    if(!suffix){
        for(auto& a:choices){
            auto h=key(x,a.z);
            for(int j=head[h&(N-1)]; j>=0; j=table[j].next)if(table[j].h==h){
                matches++;
                check(x,a.c,code,d,table[j].code);
            }
        }
        if(d==depth_limit)return;
    }
    for(int m=0;m<16;m++)if(d?ok[16*last+m]:(suffix||(firstmask&(1<<m)))){
        Row y;
        for(int i=0;i<60;i++)y[i]=x[perm[m][i]];
        walk(y,m,code|(m<<(4*d)),d+1,suffix);
    }
}
int main(){
    for(auto& m:perm)m=readrow();
    for(auto& v:ok)cin>>v;
    solved=readrow();
    Row id;
    for(int i=0;i<60;i++)id[i]=i;
    if(!(cin>>tail)||(tail!=5&&tail!=6))abort();
    N=tail==6?1<<23:1<<20;
    head.resize(N);table.reserve(tail==6?5810000:450000);
    int groups;cin>>groups;
    for(int g=0;g<groups;g++){
        q=readrow();
        for(auto& m:rename_move)cin>>m;
        int n;
        if(!(cin>>n>>depth_limit>>firstmask>>pivot) || depth_limit<0 || depth_limit>6 ||
           pivot<0 || pivot>12 || n<1 || n>576)abort();
        for(int i=0;i<pivot;i++)cin>>bridge[i];
        choices.clear();
        while(n--)choices.push_back({readrow(),readrow()});
        fill(head.begin(),head.end(),-1);table.clear();
        walk(id,0,0,0,true);
        walk(id,0,0,0,false);
        if(g%25==0||g+1==groups)cerr<<g+1<<" groups, "<<matches<<" accumulated joins\n";
    }
}
