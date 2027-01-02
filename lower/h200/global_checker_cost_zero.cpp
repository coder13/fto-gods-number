// Exact zero-cost reachability for two centre palettes and all face masks.
#include <algorithm>
#include <array>
#include <cstdint>
#include <deque>
#include <fstream>
#include <iostream>
#include <vector>
using C=std::array<int,12>;
constexpr int N=369600;
int encode(const C& c){int x=0;for(int i=0;i<12;i++)x|=c[i]<<(2*i);return x;}
int main(int argc,char**argv){
 int src[2][16][12];for(auto& side:src)for(auto& m:side)for(int& x:m)std::cin>>x;
 int ng;std::cin>>ng;if(!std::cin||ng!=12)return 2;
 C goals[2][12];for(auto& side:goals)for(auto& g:side)for(int& x:g)std::cin>>x;
 if(!std::cin)return 3;
 std::vector<int> masks[2];std::ofstream out;
 if(argc==2){
  for(auto& side:masks){int n;std::cin>>n;side.resize(n);for(int& x:side)std::cin>>x;}
  if(!std::cin)return 7;out.open(argv[1],std::ios::binary);if(!out)return 8;
 }else if(argc!=1)return 9;
 std::vector<int> rank(1<<24,-1);std::vector<C> rows;
 C c={0,0,0,1,1,1,2,2,2,3,3,3};
 do{rank[encode(c)]=rows.size();rows.push_back(c);}while(std::next_permutation(c.begin(),c.end()));
 if(rows.size()!=N)return 4;
 for(int side=0;side<2;side++){
  std::vector<std::array<int,16>> next(N);
  for(int i=0;i<N;i++)for(int m=0;m<16;m++){
   C y;for(int j=0;j<12;j++)y[j]=rows[i][src[side][m][j]];
   next[i][m]=rank[encode(y)];if(next[i][m]<0)return 5;
  }
  std::vector<int> starts;for(auto g:goals[side]){
   int k=rank[encode(g)];if(k<0)return 6;starts.push_back(k);
  }
  if(argc==2){
   for(int mask:masks[side]){
    std::vector<uint8_t> dist(N,255);std::deque<int> queue;
    for(int x:starts)if(dist[x]){dist[x]=0;queue.push_back(x);}
    while(!queue.empty()){
     int x=queue.front();queue.pop_front();int d=dist[x];
     for(int m=0;m<16;m++){
      int y=next[x][m],cost=!(mask&(1<<(m%8)));
      if(d+cost<dist[y]){dist[y]=d+cost;
       if(cost)queue.push_back(y);else queue.push_front(y);}
     }
    }
    if(std::find(dist.begin(),dist.end(),255)!=dist.end())return 10;
    out.write(reinterpret_cast<const char*>(dist.data()),dist.size());
   }
   continue;
  }
  std::vector<int> queue(N),seen(N,-1);
  for(int mask=0;mask<256;mask++){
   int head=0,tail=0;
   for(int x:starts)if(seen[x]!=mask){seen[x]=mask;queue[tail++]=x;}
   while(head<tail){int x=queue[head++];
    for(int m=0;m<16;m++)if(mask&(1<<(m%8))){int y=next[x][m];
     if(seen[y]!=mask){seen[y]=mask;queue[tail++]=y;}
    }
   }
   std::cout<<side<<' '<<mask<<' '<<tail<<'\n';
  }
 }
}
