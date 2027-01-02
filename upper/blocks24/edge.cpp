// Exact projected word counts. No hash is used as a substitute for a key.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
using Wide=unsigned __int128;
using Edge=array<uint8_t,12>;
using Arcs=array<uint32_t,16>;
using Counts=array<Wide,9>;
constexpr int D=23;
bool A(int i){return (39>>(i&7))&1;}
int opposite[8]={7,6,3,2,5,4,1,0};
void insist(bool x){if(!x)throw runtime_error("edge count check");}
string decimal(Wide x){
    if(!x)return "0";
    string r;
    for(;x;x/=10)r.push_back('0'+int(x%10));
    reverse(r.begin(),r.end());
    return r;
}
// Left cosets by independent Z/3 shifts followed by even permutations
// of the four triples. Record order of first appearance and its parity.
uint64_t key(const Edge& e){
    uint64_t k=0;
    int rank[4]={-1,-1,-1,-1},first[4]={},n=0,par=0;
    for(auto i:e){
        int t=i/3;
        if(rank[t]<0){
            for(int j=t+1;j<4;j++)par^=(rank[j]>=0);
            rank[t]=n++;first[t]=i%3;
        }
        k=k*16+3*rank[t]+(i+3-first[t])%3;
    }
    return k*2+par;
}

uint64_t two(const Edge& e){
    uint64_t k=0;
    int first[4]={-1,-1,-1,-1};
    for(auto i:e){
        if(i<6){k=k*8;continue;}
        int j=i/3;
        if(first[j]<0)first[j]=i%3;
        k=k*8+1+3*(j-2)+(i+3-first[j])%3;
    }
    return k;
}
vector<Arcs> transitions(int N,bool joint,vector<int>& goals,vector<int>& targets){
    auto rank=joint?two:key;
    Edge moves[16],solved{};
    cin.read((char*)moves,sizeof(moves));
    insist(cin.gcount()==sizeof(moves));
    for(int i=0;i<12;i++)solved[i]=i;
    vector<Edge> order{solved};
    order.reserve(N);
    unordered_map<uint64_t,int> index;
    index.reserve(N);
    index[rank(solved)]=0;
    vector<Arcs> arcs(N);
    for(size_t i=0;i<order.size();i++){
        insist(i<size_t(N));
        for(int m=0;m<16;m++){
            Edge v{};
            for(int j=0;j<12;j++)v[j]=order[i][moves[m][j]];
            auto r=index.emplace(rank(v),int(order.size()));
            if(r.second)order.push_back(v);
            arcs[i][m]=r.first->second;
        }
    }
    insist(order.size()==size_t(N));
    for(int i=0;i<12;i++){
        Edge rot;
        cin.read((char*)rot.data(),12);insist(cin.good());
        auto v=index.at(rank(rot));
        if(find(goals.begin(),goals.end(),v)==goals.end())goals.push_back(v);
    }
    insist(goals.size()==size_t(joint?12:1));
    for(auto &t:targets){
        Edge e;cin.read((char*)e.data(),12);insist(cin.good());
        t=index.at(rank(e));
    }
    for(int i=0;i<N;i++)for(int m=0;m<16;m++){
        insist(arcs[arcs[i][m]][m^8]==uint32_t(i));
        if(!i)insist((arcs[i][m]==0)==A(m));
    }
    return arcs;
}

#ifndef EDGE_LIBRARY
int main(int argc,char**argv){
    bool joint=argc==2&&string(argv[1])=="joint";
    bool stress=argc==2&&string(argv[1])=="stress";
    insist(joint||stress||argc==1);
    int N=joint?73920:246400;
    vector<int> goals;
    vector<int> targets(stress?2:0);
    auto arcs=transitions(N,joint,goals,targets);
    for(int core:{0,1}){
        if(stress&&!core)continue;
        vector<Counts> x(N),y(N);
        x[0][8]=1;
        if(stress)cout<<0<<" "<<decimal(x[targets[0]][8])<<" "<<decimal(x[targets[1]][8])<<endl;
        Wide prev=0,older=0;
        for(int d=1;d<=D;d++){
            // Slots 0..7 are counts by last face. Slot 8 is their sum.
            // A precedes its commuting opposite B. If adding A,
            // discount predecessors ending on that B as well as on A.
            Wide total=0;
            for(int j=0;j<N;j++){
                Wide all=0;
                for(int f=0;f<8;f++){
                    Wide t=0;
                    if(!core||d!=1||!A(f)){
                        auto &p=x[arcs[j][f]], &q=x[arcs[j][f+8]];
                        t=p[8]+q[8]-p[f]-q[f];
                        if(A(f))t-=p[opposite[f]]+q[opposite[f]];
                    }
                    y[j][f]=t;
                    all+=t;
                }
                y[j][8]=all;
                total+=all;
            }
            Wide norm=(d==1?Wide(core?8:16):d==2?Wide(core?96:208):12*(prev+older));
            insist(norm==total);
            older=prev;prev=norm;
            swap(x,y);
            if(stress){
                cout<<d<<" "<<decimal(x[targets[0]][8])<<" "<<decimal(x[targets[1]][8])<<endl;
                if(d==15)break;
                continue;
            }
            Wide returns=0,endB=0;
            for(int goal:goals)for(int f=0;f<8;f++){
                if(!core||!A(f))returns+=x[goal][f];
                if(!A(f))endB+=x[goal][f];
            }
            cout<<(core?"core":"all")<<" "<<d<<" "<<decimal(total)<<" "<<decimal(returns)
                <<" "<<decimal(endB)<<endl;
        }
    }
    return 0;
}
#endif
