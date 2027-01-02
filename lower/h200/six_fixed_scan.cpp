// Test a non-paired symmetry-preserving macro between two paired words.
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
string v;
int macro_no;
Row macro;
bool universal;
void lookup(const Row& x){
    visited++;
    if(!possible[edgehash(x)])return;
    L h=hashrow(x);
    int slot=h&(N-1);
    while(table[slot].key){
        auto& a=table[slot];
        if(a.key==h&&!found[a.id]&&mix(targets[a.id],a.action)==x){
            found[a.id]=true;
            cout<<a.id<<" "<<a.action<<" "<<macro_no<<" "<<v<<"\n";
        }
        slot=(slot+1)&(N-1);
    }
}
void extend(const Row& x,int d,int last,bool used){
    if(used)lookup(x);
    else{
        v+='X';
        extend(mul(x,macro),d,-1,true);
        v.pop_back();
        if(!universal)return;
    }
    if(!d)return;
    for(int i=0;i<8;i++)if(i%4!=last){
        v+=char('0'+i);
        extend(mul(x,m[i]),d-1,i%4,used);
        v.pop_back();
    }
}
int main(){
    int n,q;cin>>n>>q;
    if(n<=0||n>8500)abort();
    auto root=readrow();
    for(auto& a:m)a=readrow();
    for(int j=0;j<576;j++){posi[j]=readrow();col[j]=readrow();}
    found.resize(n);
    int pop=0;
    for(int i=0;i<n;i++){
        targets.push_back(readrow());
        for(int j=0;j<576;j++){
            auto r=mix(targets[i],j);
            possible[edgehash(r)]=1;
            L h=hashrow(r);int slot=h&(N-1);
            while(table[slot].key){
                auto& a=table[slot];
                if(a.key==h&&mix(targets[a.id],a.action)==r)break;
                slot=(slot+1)&(N-1);
            }
            if(!table[slot].key){
                table[slot]={h,U(i),U(j)};
                ++pop;
            }
        }
    }
    if(pop!=n*96)abort();
    for(macro_no=0;macro_no<q;macro_no++){
        int max;cin>>max>>universal;macro=readrow();
        if(!cin||max<0||max>7)abort();
        extend(root,max,-1,false);
    }
    cerr<<"paths "<<visited<<" images "<<pop<<"\n";
}
