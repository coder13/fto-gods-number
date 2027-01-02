// Count disjoint centre-colour assignments admitted by one layer.
// Each assignment determines its first two triples, then a split of the
// remaining six sites. Cache that last count per six-set as needed.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>
using namespace std;
using U=uint64_t;
using B=uint8_t;
using I=__int128_t;
string dec(I v){
    string s;do{s+=char(48+v%10);v/=10;}while(v);
    reverse(s.begin(),s.end());return s;
}
void ck(bool x){if(!x)throw runtime_error("triple count");}
struct Pair{int a,b;};
array<array<Pair,84>,220> nextPair;
array<array<Pair,20>,924> lastPair;
void setup(){
    vector<int> masks;
    int sizes[924]={},num=0,ix[4096]={};
    for(int a=0;a<12;a++)for(int b=a+1;b<12;b++)for(int c=b+1;c<12;c++)
        masks.push_back((1<<a)|(1<<b)|(1<<c));
    for(int i=0;i<4096;i++)if(__builtin_popcount(i)==6)ix[i]=num++;
    ck(num==924 && masks.size()==220);
    for(int i=0;i<220;i++){
        int n=0;
        for(int j=0;j<220;j++)if(!(masks[i]&masks[j])){
            int m=masks[i]|masks[j],k=ix[m];
            nextPair[i][n++]={j,ix[4095^m]};
            lastPair[k][sizes[k]++]={i,j};
        }
        ck(n==84);
    }
    for(int n:sizes)ck(n==20);
}
int count(const B *x){
    if(all_of(x,x+220,[](B b){return b==15;}))return 369600;
    int total=0;
    signed char cached[924];
    fill_n(cached,924,-1);
    for(int i=0;i<220;i++)if(x[i]&1){
        for(auto p:nextPair[i])if(x[p.a]&2){
            int n=cached[p.b];
            if(n<0){
                n=0;
                for(auto q:lastPair[p.b])n+=((x[q.a]>>2)&(x[q.b]>>3)&1);
                cached[p.b]=n;
            }
            total+=n;
        }
    }
    ck(total>0 && total<=369600);
    return total;
}
int main(int argc,char** argv){
    ck(argc==2);
    setup();
    ifstream list(string(argv[1])+"/edges");
    vector<int> hs;int h;string key;
    while(list>>key>>h)hs.push_back(h);
    ck(hs.size()==416888);
    for(int d:{3,7,8,9,10,11}){
        string name=string(argv[1])+"/t"+to_string(d);
        ifstream f(name,ios::binary);
        ofstream out(name+".counts",ios::binary);
        I total=0;U seen=0,nonsymmetric=0;
        for(int k:hs){
            B x[440];
            ck(bool(f.read((char*)x,sizeof(x))));
            U val=0;
            if(any_of(x,x+440,[](B a){return a!=0;})){
                val=U(count(x))*count(x+220);
                seen+=576/k;
                total+=I(val)*(576/k);
                if(k==1)nonsymmetric+=val;
            }
            out.write((char*)&val,sizeof(val));
        }
        ck(f.peek()==EOF && bool(out) && total%12==0);
        cout<<d<<" "<<seen<<" "<<dec(total/12*11520)<<" "<<nonsymmetric<<endl;
    }
}
