// Exact shallow labelled left-coset BFS. Input: moves, H core, H edge factors.
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <unordered_map>
#include <unordered_set>
#include <vector>
#include <stdexcept>
#include <algorithm>
using P=std::array<uint8_t,60>;
using C=std::array<uint8_t,24>;
using E=std::array<uint8_t,12>;
struct Hash {
    template<size_t N> size_t operator()(const std::array<uint8_t,N>& p) const {
        uint64_t h=1469598103934665603ULL;
        for(auto x:p){h^=x;h*=1099511628211ULL;}return h;
    }
};
P mul(const P&a,const P&b){P q;for(int i=0;i<60;i++)q[i]=a[b[i]];return q;}
P inv(const P&a){P q;for(int i=0;i<60;i++)q[a[i]]=i;return q;}
C corner(const P&p){C q;std::copy_n(p.begin(),24,q.begin());return q;}
E edge(const P&p){E q;std::copy_n(p.begin()+24,12,q.begin());return q;}
void need(bool x){if(!x)throw std::runtime_error("invalid group input");}
template<class T> void read(std::ifstream&f,T&x){need(bool(f.read((char*)&x,sizeof x)));}

#include <queue>
#include <string>
#include <functional>
struct Canon {
    std::unordered_map<C,P,Hash> ci;
    std::unordered_map<E,int,Hash> ec;
    std::vector<P> trit;
    Canon(const std::vector<P>&core,const std::vector<P>&t):trit(t){
        for(auto&x:core)need(ci.emplace(corner(x),inv(x)).second);
    }
    P key(P p){
        auto c=ci.find(corner(p));need(c!=ci.end());p=mul(p,c->second);
        E e=edge(p);auto it=ec.find(e);int best;
        if(it==ec.end()){
            E least;best=0;
            for(int i=0;i<81;i++){
                E z;for(int j=0;j<12;j++)z[j]=p[trit[i][24+j]];
                if(i==0||z<least){least=z;best=i;}
            }
            ec.emplace(e,best);
        }else best=it->second;
        return mul(p,trit[best]);
    }
};
struct Node {
    std::array<int,16> go{};
    int fail=0;bool internal=false,terminal=false;
};
int main(int argc,char**argv)try{
    need(argc==4);int depth=std::stoi(argv[3]);need(depth>=1&&depth<=6);std::ifstream f(argv[1],std::ios::binary);need(bool(f));
    std::array<P,16> moves;std::vector<P> core(11520),trit(81);
    std::array<uint8_t,256> allow;
    for(auto&x:moves)read(f,x);for(auto&x:core)read(f,x);for(auto&x:trit)read(f,x);read(f,allow);
    need(f.peek()==EOF);Canon canon(core,trit);
    std::vector<Node> nodes(1);
    auto add=[&](const std::vector<int>& w,bool terminal){
        int p=0;
        for(int m:w){
            int q=nodes[p].go[m];
            if(!q){q=nodes.size();nodes[p].go[m]=q;nodes.emplace_back();}
            p=q;
        }
        if(terminal)nodes[p].terminal=true;else nodes[p].internal=true;
    };
    for(int a=0;a<16;a++)for(int b=0;b<16;b++)
        if(!allow[16*a+b])add({a,b},false);
    std::ifstream rules(argv[2]);need(bool(rules));int n;std::vector<int>w;
    while(rules>>n){need(n>0&&n<=12);w.resize(n);for(int&i:w){rules>>i;need(bool(rules)&&i>=0&&i<16);}add(w,false);}
    P id;for(int i=0;i<60;i++)id[i]=i;
    std::unordered_set<P,Hash> known;known.insert(canon.key(id));
    uint64_t terminalCount=0,enumerated=1;
    std::vector<int> word;
    // Shortlex order uses face first, then turn direction.
    std::function<void(P,int)> visit=[&](P p,int left){
        if(!left){
            P k=canon.key(p);enumerated++;
            if(!known.insert(k).second){add(word,true);terminalCount++;}
            return;
        }
        for(int face=0;face<8;face++)for(int dir=0;dir<2;dir++){
            int m=face+8*dir;
            if(!word.empty()&&!allow[16*word.back()+m])continue;
            word.push_back(m);visit(mul(p,moves[m]),left-1);word.pop_back();
        }
    };
    for(int d=1;d<=depth;d++)visit(id,d);
    std::queue<int> q;
    for(int m=0;m<16;m++)if(nodes[0].go[m])q.push(nodes[0].go[m]);
    while(!q.empty()){
        int p=q.front();q.pop();int f=nodes[p].fail;
        nodes[p].internal|=nodes[f].internal;nodes[p].terminal|=nodes[f].terminal;
        for(int m=0;m<16;m++){
            int x=nodes[p].go[m];
            if(x){nodes[x].fail=nodes[f].go[m];q.push(x);}
            else nodes[p].go[m]=nodes[f].go[m];
        }
    }
    std::vector<uint64_t> dp(nodes.size()),next(nodes.size());dp[0]=1;
    std::vector<uint64_t> counts{1};
    for(int d=1;d<=15;d++){
        std::fill(next.begin(),next.end(),0);
        for(size_t i=0;i<nodes.size();i++)if(dp[i]&&!nodes[i].internal)
            for(int m=0;m<16;m++){
                int j=nodes[i].go[m];if(!nodes[j].internal)next[j]+=dp[i];
            }
        uint64_t n=0;for(size_t i=0;i<nodes.size();i++)if(!nodes[i].terminal)n+=next[i];
        counts.push_back(n);dp.swap(next);
    }
    std::cout<<"{\"automaton_states\":"<<nodes.size()<<",\"terminal_rules\":"<<terminalCount
             <<",\"enumerated\":"<<enumerated<<",\"accepted_by_depth\":[";
    for(size_t i=0;i<counts.size();i++)std::cout<<(i?",":"")<<counts[i];
    std::cout<<"]}\n";
}catch(const std::exception&e){std::cerr<<e.what()<<"\n";return 1;}
