#include "twist_transform.hpp"
#include <algorithm>
#include <array>
#include <chrono>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>
using namespace std;
using namespace twist_fast;
using L=uint64_t;
using B=uint8_t;
using Map=array<B,60>;
using Corner=array<B,24>;
constexpr int N=11520,NG=576,NM=17,T=NM*NG;
Mapping mappings[T];
Shuffle shuffles[T];
struct LUT{
    L a[6][256]{};
    void build(const Mapping& m,bool recolor){
        for(int k=0;k<24;++k){
            int p=m.from[k];
            for(int i=0;i<256;++i){
                int c=(i>>(2*(p%4)))&3;
                if(recolor)c=m.relabel[palette(59-k)][c];
                a[p/4][i]|=L(c)<<(2*k);
            }
        }
    }
    L operator()(L x)const{
        L y=0;
        for(int j=0;j<6;++j)y|=a[j][(x>>(8*j))&255];
        return y;
    }
};
struct Factored{
    LUT* pos;
    L stay=0,cross=0,offset=0;
    void build(const Mapping& m,LUT* p){
        pos=p;
        for(int i=0;i<24;++i){
            auto c=m.relabel[palette(59-i)];
            // Every permutation of four 2-bit values is affine over F2.
            if((c[0]^c[1]^c[2])!=c[3])abort();
            unsigned lo=c[0]^c[1],hi=c[0]^c[2];
            stay|=L((lo&1)|(hi&2))<<(2*i);
            cross|=L((lo&2)|(hi&1))<<(2*i);
            offset|=L(c[0])<<(2*i);
        }
    }
    L operator()(L x)const{
        L a=(*pos)(x);
        L b=((a&0x555555555555ULL)<<1)|((a&0xaaaaaaaaaaaaULL)>>1);
        return (a&stay)^(b&cross)^offset;
    }
};
Factored factored[T];
LUT plain[T],sharedPos[48*NM];
Corner corners[N];
uint16_t cm[NM][N],cg[NG][N];
Map actions[NG],colors[NG],moves[NM];
int rankof(const Corner& x){
    auto it=lower_bound(begin(corners),end(corners),x);
    if(it==end(corners)||*it!=x)abort();
    return it-corners;
}
template<class R>void readrow(R& r){
    if(!cin.read(reinterpret_cast<char*>(r.data()),r.size()))abort();
}
void setup(){
    for(auto& x:corners)readrow(x);
    for(auto& m:moves)readrow(m);
    vector<Map> distinct;
    for(int g=0;g<NG;++g){
        readrow(actions[g]); readrow(colors[g]);
        int pos=find(distinct.begin(),distinct.end(),actions[g])-distinct.begin();
        bool fresh=pos==int(distinct.size());
        if(fresh)distinct.push_back(actions[g]);
        for(int m=0;m<NM;++m){
            int t=g*NM+m;
            Mapping& r=mappings[t];
            r.build(moves[m],actions[g],colors[g]);
            shuffles[t].build(r);
            plain[t].build(r,true);
            auto p=&sharedPos[pos*NM+m];
            if(fresh)p->build(r,false);
            factored[t].build(r,p);
        }
        for(int i=0;i<N;++i){
            Corner y;
            for(int j=0;j<24;++j)y[j]=colors[g][corners[i][actions[g][j]]];
            cg[g][i]=rankof(y);
        }
    }
    if(distinct.size()!=48)abort();
    for(int m=0;m<NM;++m)for(int i=0;i<N;++i){
        Corner y;
        for(int j=0;j<24;++j)y[j]=corners[i][moves[m][j]];
        cm[m][i]=rankof(y);
    }
}
struct Input{L x;int t;};
template<int which> L apply(Input z){
    L y;
    if constexpr(which==0)y=mappings[z.t].scalar(z.x);
    if constexpr(which==1)y=plain[z.t](z.x);
    if constexpr(which==2)y=factored[z.t](z.x);
    if constexpr(which==3)y=shuffles[z.t](z.x);
    return y|(L(cg[z.t/NM][cm[z.t%NM][z.x>>48]])<<48);
}
int main(){
    setup();
    mt19937 rng(987);
    constexpr size_t count=1<<18;
    vector<Input> samples(count);
    vector<L> output(count),reference(count);
    for(int group:{1,16,256,4096}){
        int t=0;
        for(size_t i=0;i<count;++i){
            if(i%group==0)t=group==1 && i<T ? i:rng()%T;
            L x=(L(rng()%N)<<48);
            for(int side=0;side<2;++side){
                array<int,12> a{0,0,0,1,1,1,2,2,2,3,3,3};
                shuffle(a.begin(),a.end(),rng);
                int j=0;
                for(int k=0;k<24;++k)if(palette(59-k)==side)x|=L(a[j++])<<(2*k);
            }
            samples[i]={x,t};
            reference[i]=apply<0>(samples[i]);
            if(group==1 && i<T){
                // Independent raw forward action for every move/transport.
                constexpr int colorsBySite[2][4]={{36,37,38,41},{39,40,42,43}};
                Map row{};
                copy(corners[x>>48].begin(),corners[x>>48].end(),row.begin());
                for(int j=36;j<60;++j)row[j]=colorsBySite[palette(j)][(x>>(2*(59-j)))&3];
                for(int j=0;j<60;++j)if(j<24||j>=36){
                    int label=colors[t/NM][row[moves[t%NM][actions[t/NM][j]]]];
                    int got=j<24?corners[reference[i]>>48][j]:colorsBySite[palette(j)][(reference[i]>>(2*(59-j)))&3];
                    if(label!=got)abort();
                }
            }
        }
        array<vector<double>,4> times;
        auto test=[&](int k,auto f){
            auto start=chrono::steady_clock::now();
            for(size_t i=0;i<count;++i)output[i]=f(samples[i]);
            times[k].push_back(chrono::duration<double,nano>(chrono::steady_clock::now()-start).count()/count);
            if(reference!=output)abort();
        };
        for(int pass=0;pass<8;++pass)
            for(int i=0;i<4;++i)switch((i+pass)%4){
                case 0:test(0,[](Input x){return apply<0>(x);});break;
                case 1:test(1,[](Input x){return apply<1>(x);});break;
                case 2:test(2,[](Input x){return apply<2>(x);});break;
                case 3:test(3,[](Input x){return apply<3>(x);});break;
            }
        cout<<"group "<<group<<" ns/row scalar LUT factored NEON";
        for(auto& v:times){sort(v.begin(),v.end());cout<<" "<<(v[3]+v[4])/2;}
        cout<<endl;
    }
    cout<<"Checked "<<T<<" full transforms and "<<count*4<<" packed rows, NEON bytes "<<sizeof(shuffles)<<endl;
}
