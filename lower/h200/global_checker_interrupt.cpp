// Count the B* A B* suffixes modulo a proven commuting three-cycle.
// Input: 16 native 60-site permutations, in move order.
#include <array>
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <map>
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
  std::array<P,16> m;
  for(auto& p:m) for(auto& v:p) {int x; if(!(std::cin>>x)||x<0||x>=60)return 1; v=x;}
  P id; for(int i=0;i<60;i++)id[i]=i;
  // Input face lists follow the project's native checkerboard convention.
  int B[4]={3,4,6,7}, A[4]={0,1,2,5};
  std::vector<int> gen;
  for(int b:B){gen.push_back(b);gen.push_back(b+8);}
  std::vector<P> group={id};
  std::vector<int> dist={0};
  std::unordered_map<P,int,Hash> idx;
  idx.reserve(1000000); idx[id]=0;
  for(size_t i=0;i<group.size();i++) {
    P p=group[i]; int d=dist[i];
    for(int g:gen) {
      P q=mul(p,m[g]);
      auto [it,fresh]=idx.emplace(q,group.size());
      if(fresh){group.push_back(q);dist.push_back(d+1);}
    }
  }
  if(group.size()!=933120)return 2;
  std::cout<<"size "<<group.size()<<"\n";
  std::map<int,int> hist; for(int d:dist) hist[d]++;
  for(auto [d,n]:hist)std::cout<<"hist "<<d<<" "<<n<<"\n";
  auto inv=[](const P& p){P q;for(int i=0;i<60;i++)q[p[i]]=i;return q;};
  std::array<int,12> ball{};
  for(int d:dist) if(d<=10) ball[d+1]++;
  for(int i=1;i<12;i++)ball[i]+=ball[i-1]; // ball[r+1] is number at distance <=r
  for(int a:A) for(int sign:{0,8}) {
    int aa=a+sign; P ai=inv(m[aa]);
    std::vector<int> K,phi;
    for(size_t i=0;i<group.size();i++){
      auto it=idx.find(mul(ai,mul(group[i],m[aa])));
      if(it!=idx.end()){K.push_back(i);phi.push_back(it->second);}
    }
    if(K.empty())return 6;
    // Choose the least BFS-index representative of each right K coset.
    std::vector<uint8_t> seen(group.size(),0);
    std::vector<int> reps;
    std::vector<std::vector<int>> uk;
    for(size_t u=0;u<group.size();u++)if(!seen[u]){
      reps.push_back(u); uk.emplace_back();
      for(int k:K){
        auto it=idx.find(mul(group[u],group[k]));
        if(it==idx.end()||seen[it->second])return 7;
        seen[it->second]=1;uk.back().push_back(it->second);
      }
    }
    if(reps.size()*K.size()!=group.size())return 8;
    // For each k, only z0 within 10-d(uk) is relevant. Precompute
    // z=z0*phi(k)^-1 for the largest such radius among representatives.
    std::vector<int> radius(K.size(),-1);
    for(const auto& row:uk)for(size_t k=0;k<K.size();k++)
      radius[k]=std::max(radius[k],10-dist[row[k]]);
    std::vector<std::vector<int>> back(K.size());
    for(size_t k=0;k<K.size();k++){
      if(radius[k]<0)continue;
      P pi=inv(group[phi[k]]);
      int lim=ball[radius[k]+1];
      back[k].reserve(lim);
      for(int z0=0;z0<lim;z0++){
        auto it=idx.find(mul(group[z0],pi));
        if(it==idx.end())return 9;
        back[k].push_back(it->second);
      }
    }
    std::vector<int> stamp(group.size(),-1),best(group.size(),99), touched;
    std::array<uint64_t,11> counts{};
    for(size_t r=0;r<reps.size();r++){
      touched.clear();
      for(size_t k=0;k<K.size();k++){
        int du=dist[uk[r][k]], lim=10-du;
        if(lim<0)continue;
        for(int z0=0;z0<ball[lim+1];z0++){
          int z=back[k][z0],cost=du+dist[z0];
          if(stamp[z]!=(int)r){stamp[z]=r;best[z]=cost;touched.push_back(z);}
          else if(cost<best[z])best[z]=cost;
        }
      }
      for(int z:touched)counts[best[z]]++;
    }
    std::cout<<"inter "<<aa<<" "<<K.size()<<" "<<reps.size();
    uint64_t sum=0;
    for(auto v:counts){sum+=v;std::cout<<" "<<sum;}
    std::cout<<"\n";
  }
}
