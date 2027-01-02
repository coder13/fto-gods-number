#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <unordered_map>
#include <vector>
using P=std::array<uint8_t,12>;
P id(){P p;for(int i=0;i<12;i++)p[i]=i;return p;}
P mul(const P&a,const P&b){P p;for(int i=0;i<12;i++)p[i]=a[b[i]];return p;}
P inv(const P&a){P p;for(int i=0;i<12;i++)p[a[i]]=i;return p;}
uint64_t pack(const P&a){uint64_t x=0;for(int i=0;i<12;i++)x|=(uint64_t)a[i]<<(4*i);return x;}
int main(){
 P moves[16],goals[12],hs[2][81];int cost[81]={};
 for(auto &p:moves)for(auto &v:p){int x;std::cin>>x;v=x;}
 for(auto &p:goals)for(auto &v:p){int x;std::cin>>x;v=x;}
 int count;std::cin>>count;if(!std::cin||count!=4)return 1;
 std::vector<P> targets(count);
 for(auto &p:targets)for(auto &v:p){int x;std::cin>>x;v=x;}
 if(!std::cin)return 2;
 int faces[2][4]={{0,1,2,5},{3,4,6,7}};
 for(int j=0;j<81;j++){
  int n=j;for(int k=0;k<4;k++){cost[j]+=n%3!=0;n/=3;}
  for(int s=0;s<2;s++){
   P p=id();n=j;
   for(int f:faces[s]){int t=n%3;n/=3;while(t--)p=mul(p,moves[f]);}
   hs[s][j]=p;
  }
 }
 struct Entry{uint8_t cost,a,b,c;};
 int best[4]={99,99,99,99},frame[4]={},side[4]={},path[4][6]={};
 uint64_t probes=0;
 for(int s=0;s<2;s++){
  struct Tail{P back;int cost,d,e,f;};std::vector<Tail> tails;
  for(int d=0;d<81;d++)for(int e=0;e<81;e++)for(int f=0;f<81;f++){
   P tail=mul(hs[1-s][d],mul(hs[s][e],hs[1-s][f]));
   tails.push_back({inv(tail),cost[d]+cost[e]+cost[f],d,e,f});
  }
  for(int g=0;g<12;g++){
   std::unordered_map<uint64_t,Entry> prefix;prefix.reserve(600000);
   for(int a=0;a<81;a++)for(int b=0;b<81;b++)for(int c=0;c<81;c++){
    P p=mul(goals[g],mul(hs[s][a],mul(hs[1-s][b],hs[s][c])));
    Entry e={(uint8_t)(cost[a]+cost[b]+cost[c]),(uint8_t)a,(uint8_t)b,(uint8_t)c};
    auto [it,insert]=prefix.emplace(pack(p),e);
    if(!insert&&e.cost<it->second.cost)it->second=e;
   }
   for(int i=0;i<count;i++)for(const auto &tail:tails){
    probes++;
    auto it=prefix.find(pack(mul(targets[i],tail.back)));
    if(it==prefix.end())continue;
    int c=it->second.cost+tail.cost;
    if(c<best[i]){
     best[i]=c;frame[i]=g;side[i]=s;
     path[i][0]=it->second.a;path[i][1]=it->second.b;path[i][2]=it->second.c;
     path[i][3]=tail.d;path[i][4]=tail.e;path[i][5]=tail.f;
    }
   }
  }
 }
 std::cout<<"{\"probes\":"<<probes<<",\"rows\":[";
 for(int i=0;i<count;i++){
  if(i)std::cout<<",";
  if(best[i]==99)return 3;
  P q=goals[frame[i]];
  for(int j=0;j<6;j++)q=mul(q,hs[side[i]^(j%2)][path[i][j]]);
  if(q!=targets[i])return 4;
  std::cout<<"{\"turns\":"<<best[i]<<",\"goal\":"<<frame[i]<<",\"side\":"<<side[i]<<",\"path\":[";
  for(int j=0;j<6;j++){if(j)std::cout<<",";std::cout<<path[i][j];}
  std::cout<<"]}";
 }
 std::cout<<"]}\n";
}
