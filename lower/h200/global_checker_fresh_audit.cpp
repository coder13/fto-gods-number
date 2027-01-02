// Full framed edge permutations, independent of directed stripe tests.
#include <cassert>
#include <cstdio>
#include <algorithm>
#include <array>
#include <set>
#include <unordered_set>
#include <iostream>
using namespace std;
using E=array<unsigned char,12>;
E readEdge(){
    E x;assert(fread(x.data(),1,12,stdin)==12);
    E y=x;sort(y.begin(),y.end());
    for(int i=0;i<12;i++)assert(y[i]==i);
    return x;
}
E mul(E a,E b){E c;for(int i=0;i<12;i++)c[i]=a[b[i]];return c;}
using U=unsigned long long;
U encode(E x){U a=0;for(int i:x)a=a*16+i;return a;}
int main(){
    array<E,12> rot;
    array<E,81> tails;
    array<E,576> ps,cs;
    set<pair<E,E>> group;
    for(auto &x:rot)x=readEdge();
    for(auto &x:tails)x=readEdge();
    for(int i=0;i<576;i++){
        ps[i]=readEdge();cs[i]=readEdge();
        group.emplace(ps[i],cs[i]);
    }
    assert(group.size()==576);
    unordered_set<U> old,seen;
    for(int i=0;i<9940;i++){
        E x=readEdge();
        for(auto t:tails){
            E y=mul(x,t);
            for(auto r:rot)if(y[r[0]]==0)old.insert(encode(mul(y,r)));
        }
    }
    assert(old.size()==9940*81);
    U total=0,kept=0;
    for(int i=0;i<206;i++){
        E x=readEdge();
        for(auto t:tails){
            int cost=getchar();assert(cost>=0&&cost<=2);
            if(!cost)continue;
            E y=mul(x,t);
            set<U> orbit;
            int pins=0;
            for(int j=0;j<576;j++){
                E z=mul(cs[j],mul(y,ps[j]));
                U k=encode(z);
                orbit.insert(k);
                if(z[0]==0){
                    assert(!old.count(k));
                    assert(seen.insert(k).second);
                    pins++;
                }
            }
            assert(orbit.size()==576&&pins==48);
            kept++;total+=11519ULL*(11521-cost);
        }
    }
    assert(getchar()==EOF);
    cout<<"old "<<old.size()<<" kept "<<kept<<" pinned "<<seen.size()<<" classes "<<total<<"\n";
}
