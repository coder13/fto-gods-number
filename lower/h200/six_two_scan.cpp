// Use one inversion-fixed block from solved (possibly preceded by
// paired turns) and a second universal block, plus paired turns.
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wreturn-type"
#define main original_entry
#include "six_pair_search.cpp"
#undef main
#pragma GCC diagnostic pop
array<unsigned char,1<<20> possible;
unsigned edgehash(const Row& x){
    unsigned k=0;
    for(int j=24;j<36;j++)k=31*k+x[j];
    return (k*2654435761u)>>12;
}
Row mul(const Row& a,const Row& b){
    Row x;
    for(int j=0;j<60;j++)x[j]=a[b[j]];
    return x;
}
struct Macro{Row a;int n;bool universal;};
vector<Macro> initial,extra;
string v;
int fst,snd;
void lookup(const Row& x){
    visited++;
    if(!possible[edgehash(x)])return;
    L h=hashrow(x);
    int slot=h&(N-1);
    while(table[slot].key){
        auto& a=table[slot];
        if(a.key==h&&!found[a.id]&&mix(targets[a.id],a.action)==x){
            found[a.id]=true;
            cout<<a.id<<" "<<a.action<<" "<<fst<<" "<<snd<<" "<<v<<"\n";
        }
        slot=(slot+1)&(N-1);
    }
}
void extend(const Row& x,int d,int last,int phase){
    int minimum=0;
    if(phase==2)lookup(x);
    if(phase==1){
        minimum=8;
        v+='Y';
        for(snd=0;snd<int(extra.size());snd++){
            auto& b=extra[snd];
            if(b.n>d)break;
            extend(mul(x,b.a),d-b.n,-1,2);
        }
        v.pop_back();
    }
    if(phase==0){
        auto& a=initial[fst];
        minimum=a.n+8;
        v+='X';
        extend(mul(x,a.a),d-a.n,-1,1);
        v.pop_back();
        if(!a.universal)return;
    }
    if(d<minimum+2)return;
    for(int i=0;i<8;i++)if(i%4!=last){
        v+=char('0'+i);
        extend(mul(x,m[i]),d-2,i%4,phase);
        v.pop_back();
    }
}
int main(){
    int n,q,r;cin>>n>>q>>r;
    if(n<=0||n>8500)abort();
    auto root=readrow();
    for(auto& a:m)a=readrow();
    for(int j=0;j<576;j++){posi[j]=readrow();col[j]=readrow();}
    found.resize(n);
    int pop=0;
    for(int i=0;i<n;i++){
        targets.push_back(readrow());
        for(int j=0;j<576;j++){
            auto z=mix(targets[i],j);
            possible[edgehash(z)]=1;
            L h=hashrow(z);int slot=h&(N-1);
            while(table[slot].key){
                auto& a=table[slot];
                if(a.key==h&&mix(targets[a.id],a.action)==z)break;
                slot=(slot+1)&(N-1);
            }
            if(!table[slot].key){
                table[slot]={h,U(i),U(j)};
                ++pop;
            }
        }
    }
    if(pop!=n*96)abort();
    for(int i=0;i<q+r;i++){
        Macro a;cin>>a.n>>a.universal;
        a.a=readrow();
        if(!cin||a.n<8||a.n>12)abort();
        (i<q?initial:extra).push_back(a);
    }
    for(fst=0;fst<q;fst++)extend(root,23,-1,0);
    cerr<<"paths "<<visited<<" images "<<pop<<"\n";
}
