// Bound the coloured B* or B* A B* endpoints by normalized keys and H phases.
// Input: 16 native 60-site permutations, in move order.
#include <array>
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <map>
#include <set>
#include <unordered_map>
#include <vector>
using P = std::array<uint8_t,60>;
struct Hash {
  size_t operator()(const P& p) const {
    uint64_t h=1469598103934665603ULL;
    for (auto x:p) {h^=x; h*=1099511628211ULL;}
    return h;
  }
};
P mul(const P& a,const P& b) {
  P c; for (int i=0;i<60;i++) c[i]=a[b[i]]; return c;
}
int main() {
  std::array<P,16> m; P solved;
  for(auto& p:m) for(auto& v:p){int x;if(!(std::cin>>x)||x<0||x>=60)return 1;v=x;}
  for(auto& v:solved){int x;if(!(std::cin>>x)||x<0||x>=60)return 1;v=x;}
  auto inv=[](const P& p){P q;for(int i=0;i<60;i++)q[p[i]]=i;return q;};
  auto ck=[](const P& p){P q{};std::copy_n(p.begin(),24,q.begin());return q;};
  P id;for(int i=0;i<60;i++)id[i]=i;
  int B[4]={3,4,6,7}, A[4]={0,1,2,5};
  std::vector<int> gen;for(int b:B){gen.push_back(b);gen.push_back(b+8);}
  std::vector<P> group={id};std::vector<int> dist={0};
  std::vector<std::array<int,8>> arcs;
  std::unordered_map<P,int,Hash> idx;idx.reserve(1000000);idx[id]=0;
  for(size_t i=0;i<group.size();i++){
    P p=group[i];int d=dist[i];std::array<int,8> row;
    for(int j=0;j<8;j++){
      P q=mul(p,m[gen[j]]);
      auto [it,fresh]=idx.emplace(q,group.size());int k=it->second;
      if(fresh){group.push_back(q);dist.push_back(d+1);}row[j]=k;
    }
    arcs.push_back(row);
  }
  if(group.size()!=933120)return 2;
  std::unordered_map<P,int,Hash> corner;
  std::vector<int> kernel;
  for(size_t i=0;i<group.size();i++){
    corner.emplace(ck(group[i]),i);
    if(ck(group[i])==ck(id))kernel.push_back(i);
  }
  if(corner.size()!=11520||kernel.size()!=81)return 3;
  std::set<std::array<uint8_t,12>> edgeKernel;
  for(int i:kernel){
    std::array<uint8_t,12> e;
    std::copy_n(group[i].begin()+24,12,e.begin());edgeKernel.insert(e);
  }
  if(edgeKernel.size()!=81)return 7;
  for(int i=0;i<12;i++)if(solved[24+i]!=24+i)return 8;
  // Verify the corner projection acts freely on the solved colour row.
  std::unordered_map<P,int,Hash> visible;
  for(auto [key,i]:corner)visible.emplace(ck(mul(solved,group[i])),i);
  if(visible.size()!=11520)return 4;
  std::unordered_map<P,std::vector<std::pair<int,int>>,Hash> sources;
  sources[solved].push_back({0,0});
  int sourceCount=1;
  for(int a:A)for(int sign:{0,8}){
    int aa=a+sign;

    for(size_t u=0;u<group.size();u++){
      if(dist[u]>10)continue;
      P p=mul(group[u],m[aa]);
      auto ci=corner.find(ck(inv(p)));
      if(ci==corner.end())return 5;
      P q=mul(p,group[ci->second]);
      int best=-1;P bestp{};
      for(int l:kernel){
        P v=mul(q,group[l]);
        if(best<0||std::lexicographical_compare(v.begin()+24,v.begin()+36,bestp.begin()+24,bestp.begin()+36))
          {best=l;bestp=v;}
      }
      P hn=mul(group[ci->second],group[best]);
      auto hi=idx.find(inv(hn));if(hi==idx.end())return 6;
      P key=mul(solved,bestp);
      sources[key].push_back({hi->second,dist[u]+1});sourceCount++;
    }
  }
    // Every source is key * phase. Counting reachable phases per key
    // overcounts if distinct phases or keys represent the same coloured state.
    std::array<uint64_t,12> hist{};
    std::vector<int> stamp(group.size(),-1),best(group.size(),99);
    int serial=0;
    for(const auto& entry:sources){
      std::array<std::vector<int>,12> queue;
      auto relax=[&](int v,int d){
        if(stamp[v]!=serial||d<best[v]){
          stamp[v]=serial;best[v]=d;queue[d].push_back(v);
        }
      };
      for(auto [v,d]:entry.second)relax(v,d);
      for(int d=0;d<=11;d++){
        for(size_t k=0;k<queue[d].size();k++){
          int v=queue[d][k];if(stamp[v]!=serial||best[v]!=d)continue;
          hist[d]++;
          if(d<11)for(int w:arcs[v])relax(w,d+1);
        }
      }
      serial++;
    }
    std::cout<<"union "<<sources.size()<<" "<<sourceCount;
    uint64_t total=0;for(auto n:hist){total+=n;std::cout<<" "<<total;}
    std::cout<<"\n"<<std::flush;
}
