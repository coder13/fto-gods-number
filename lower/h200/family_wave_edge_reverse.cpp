// Exact edge-only distance to any solved frame, up to twelve turns.
// Reuses the rank and permutation operations of the run census.
#define main edge_runs_unused_main
#include "family_wave_edge_runs.cpp"
#undef main
#include <unordered_set>
#include <limits>

int main(int argc,char**argv)try{
 ck(argc==2);std::ifstream in(argv[1]);ck(bool(in));
 auto read=[&](){P p;int seen=0;
  for(int j=0;j<12;j++){int v;ck(bool(in>>v)&&v>=0&&v<12&&!(seen&(1<<v)));
   p[j]=v;seen|=1<<v;}
  return p;};
 P gen[16],f[12];for(auto &p:gen)p=read();for(auto &p:f)p=read();
 unsigned n;ck(bool(in>>n));std::vector<P> queries;for(unsigned i=0;i<n;i++)queries.push_back(read());
 // One byte per even permutation. The multi-source ball is exact to depth 6.
 std::vector<uint8_t> dist(N,255);std::vector<P> layer;
 for(auto p:f){auto r=rank_even(p);if(dist[r]==255){dist[r]=0;layer.push_back(p);}}
 for(int d=1;d<=6;d++){
  std::vector<P> next;
  for(auto p:layer)for(auto m:gen){P q=mul(p,m);auto r=rank_even(q);
   if(dist[r]==255){dist[r]=d;next.push_back(q);}}
  layer.swap(next);
 }
 for(auto p:queries){
  int answer=dist[rank_even(p)];
  if(answer==255){
   std::unordered_set<uint32_t> seen{rank_even(p)};std::vector<P> q{p};
   for(int d=1;d<=6&&answer==255;d++){
    std::vector<P> next;
    for(auto x:q){
     for(auto m:gen){P y=mul(x,m);auto r=rank_even(y);
      if(!seen.insert(r).second)continue;
      if(dist[r]!=255){ck(dist[r]==6);answer=6+d;break;}
      next.push_back(y);
     }
     if(answer!=255)break;
    }
    q.swap(next);
   }
  }
  std::cout<<(answer==255?-1:answer)<<"\n";
 }
}catch(const std::exception&e){std::cerr<<e.what()<<"\n";return 1;}
