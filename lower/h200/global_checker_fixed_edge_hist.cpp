// Fixed-frame edge projection. Each even 12-permutation is determined by its
// first ten entries. Transitions are supplied as inverse site permutations.
#include <array>
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>
using namespace std;
using E=array<int,10>;
constexpr int N=239500800;
int rank10(const E& e){
    int used=0,r=0;
    for(int i=0;i<10;i++){
        int x=e[i];r=r*(12-i)+x-__builtin_popcount(unsigned(used&((1<<x)-1)));
        used|=1<<x;
    }
    return r;
}
E decode10(int r){
    E e;int digits[10];
    for(int i=9;i>=0;i--){digits[i]=r%(12-i);r/=12-i;}
    int bits=4095;
    for(int i=0;i<10;i++){
        int b=bits;for(int j=0;j<digits[i];j++)b&=b-1;
        int x=__builtin_ctz(unsigned(b));e[i]=x;bits^=1<<x;
    }
    return e;
}
int main(){
    int tr[16][12];
    for(auto& row:tr)for(int& x:row)if(!(cin>>x))return 2;
    E goal;for(int i=0;i<10;i++)goal[i]=i;
    vector<uint8_t> dist(N,255);
    vector<uint32_t> queue;queue.reserve(N);
    dist[rank10(goal)]=0;queue.push_back(rank10(goal));
    array<uint64_t,64> hist{};hist[0]=1;int maximum=0;
    for(size_t head=0;head<queue.size();head++){
        int r=queue[head];E e=decode10(r);
        if(rank10(e)!=r)throw runtime_error("rank");
        int d=dist[r]+1;
        for(auto& m:tr){
            E f;for(int j=0;j<10;j++)f[j]=m[e[j]];
            int t=rank10(f);
            if(dist[t]==255){
                if(d>=64)throw runtime_error("diameter");
                dist[t]=d;queue.push_back(t);hist[d]++;maximum=max(maximum,d);
            }
        }
    }
    if(queue.size()!=N)throw runtime_error("disconnected");
    // Independently check the Bellman inequalities and existence of descents.
    uint64_t checked=0;
    for(int r=0;r<N;r++){
        E e=decode10(r);bool descent=dist[r]==0;
        for(auto& m:tr){
            E f;for(int j=0;j<10;j++)f[j]=m[e[j]];
            int d=dist[rank10(f)];
            if(d+1<dist[r])throw runtime_error("Bellman");
            descent|=d+1==dist[r];checked++;
        }
        if(!descent)throw runtime_error("descent");
    }
    cout<<"{\"states\":"<<queue.size()<<",\"diameter\":"<<maximum
        <<",\"checked_arcs\":"<<checked<<",\"histogram\":[";
    for(int d=0;d<=maximum;d++){if(d)cout<<",";cout<<hist[d];}
    cout<<"]}\n";
}
