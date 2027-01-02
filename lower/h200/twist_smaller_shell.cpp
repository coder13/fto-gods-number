// Instrument the packed shell implementation without modifying it.
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wreturn-type"
#define main packed_main
#include "twist_packed.cpp"
#undef main
#pragma GCC diagnostic pop
using namespace std;
L label(U e,S c){return L(e)*C+c;}
S canon(U e,S c){
    S m=c;
    for(auto g:ties[e])m=min(m,symCorner[g][c]);
    return m;
}
S order(U e,S c){
    S n=1;
    for(auto g:ties[e])n+=(symCorner[g][c]==c);
    return n;
}
void profile(const Layer& front,int depth,bool expect){
    unordered_map<L,U> cnt;
    for(U e=0;e<N;e++)for(auto x:front[e])cnt[label(e,x>>48)]++;
    L zero=0,zeroTest=0,base=0,small=0,full=0,nonempty=0,refined=0;
    L hits=0,found=0;
    for(U e=0;e<N;e++){
        auto& rows=front[e];if(rows.empty())continue;
        Keys k;k.clear(rows.size());
        for(auto x:rows)k.insert(x);
        for(auto x:rows){
            auto y=flipped(e,x);
            zero++;hits+=k.has(y);
            if(x<=y&&cnt.count(label(e,y>>48))){zeroTest++;found+=k.has(y);}
        }
        for(auto a:incoming[e]){
            U i=a.from;
            for(auto x:front[i]){
                base+=i<=e;
                small+=make_pair(front[i].size()*orderH[i],i)<=make_pair(rows.size()*orderH[e],e);
                auto y=transport<true>(e,x,a);
                hits+=k.has(y);full++;
                S c=x>>48;
                S b=canon(e,flipCorner[symCorner[a.g][moveCorner[a.m][c]]]);
                check((y>>48)==b,"destination corner");
                L u=label(i,c),v=label(e,b);
                if(!cnt.count(v))continue;
                nonempty++;
                if(make_pair(L(cnt[u])*order(i,c),u)<=make_pair(L(cnt[v])*order(e,b),v)){
                    refined++;found+=k.has(y);
                }
            }
        }
    }
    check(bool(hits)==expect&&bool(found)==expect,"lost crossing");
    cout<<depth<<' '<<zero<<' '<<zeroTest<<' '<<full<<' '<<base<<' '<<small<<' '<<nonempty<<' '<<refined<<' '<<hits<<' '<<found<<endl;
}
int main(){
    threads=2;
    ifstream f("model",ios::binary);
    read(f,solved);read(f,D);read(f,moves);read(f,corners);
    for(int g=0;g<G;g++){read(f,pos[g]);read(f,col[g]);}
    for(U i=0;i<N;i++){read(f,edges[i]);read(f,orderH[i]);}
    read(f,control);check(f.peek()==EOF,"model tail");
    buildMoves();buildGraph();
    cout<<"depth zero zero-refined both index smaller occupied corner-smaller orig-hits hits"<<endl;
    for(int a:{1,2}){
        Layer seed(N);
        for(int j=a;j<2*a;j++)seed[edgeOf(control[j])].push_back(pack(control[j]));
        profile(seed,-a,true);
    }
    Layer prev(N),front(N);
    front[edgeOf(control[0])].push_back(pack(control[0]));
    for(int d=0;d<=6;d++){
        profile(front,d,false);
        if(d==6)break;
        Layer next(N);
        advance(front,prev,&next);
        prev.swap(front);front.swap(next);
    }
}
