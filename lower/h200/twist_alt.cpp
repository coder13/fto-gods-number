// Test X P inv(X) inv(P), X = A inv(B).
// Join inv(A) T P A and inv(B) P B on corner and edge sites, then test colours.
// The first turn is fixed for speed. Failure provides no distance evidence.
#include <array>
#include <algorithm>
#include <iostream>
#include <vector>
#include <string>
using namespace std;
using Row=array<unsigned char,60>;
using U=unsigned;
struct Entry {Row a;U word;int next;};
vector<Entry> bank;
int head[1<<16];
Row P,T,TP,s,moveP[16],inverseP;
int allow[16][16],renameMove[16];
string digits="0123456789abcdef";
Row read(){
    Row r;
    for(auto& x:r){int n;if(!(cin>>n)||n<0||n>=60)abort();x=n;}
    return r;
}
Row product(const Row& a,const Row& b){
    Row r;
    for(int i=0;i<60;i++)r[i]=a[b[i]];
    return r;
}
Row inverse(const Row& x){
    Row r;
    for(int i=0;i<60;i++)r[x[i]]=i;
    return r;
}
string word(U w){
    string a;
    while(w>1){a.push_back(digits[w&15]);w>>=4;}
    reverse(a.begin(),a.end());
    return a;
}
string undo(string w){
    reverse(w.begin(),w.end());
    for(auto& c:w)c=digits[digits.find(c)^8];
    return w;
}
unsigned long long joins=0;
template<bool left>
void visit(const Row& x,int rem,U w){
    if(rem){
        for(int m=0;m<16;++m)if(w==1||allow[w&15][m])
            visit<left>(product(x,moveP[m]),rem-1,w*16+m);
        return;
    }
    auto& p=left?TP:P;
    unsigned char inv[36],v[18];
    for(int j=0;j<36;j++)inv[x[j]]=j;
    U h=0;
    for(int j=0;j<18;j++){
        int i=j<6?j*4:18+j;
        v[j]=inv[p[x[i]]];
        h=31*h+v[j];
    }
    int& first=head[(h*2654435761u)>>16];
    if(left){
        bank.push_back({x,w,first});
        first=int(bank.size())-1;
    }else for(int k=first;k!=-1;k=bank[k].next){
        auto& a=bank[k].a;
        bool ok=true;
        for(int j=0;j<18;j++){
            int i=j<6?j*4:18+j;
            if(a[v[j]]!=TP[a[i]]){ok=false;break;}
        }
        if(!ok)continue;
        ++joins;
        Row y=product(a,inverse(x));
        for(int j=36;j<60;j++)if(s[y[P[j]]]!=s[P[y[j]]]){ok=false;break;}
        if(ok){
            string z=word(bank[k].word)+undo(word(w));
            string u=undo(z);
            for(auto& c:u)c=digits[renameMove[digits.find(c)]];
            cout<<z<<u<<endl;
            exit(0);
        }
    }
}
int main(){
    s=read();T=read();
    for(auto& r:moveP)r=read();
    for(auto& a:allow)for(int& b:a)cin>>b;
    int n;cin>>n;
    for(int i=0;i<n;++i){
        P=read();TP=product(T,P);
        for(int& m:renameMove)cin>>m;
        fill(begin(head),end(head),-1);
        bank.clear();joins=0;
        visit<true>(moveP[0],4,16);
        visit<false>(product(P,inverse(P)),6,1);
        cerr<<i<<" joins "<<joins<<endl;
    }
}
