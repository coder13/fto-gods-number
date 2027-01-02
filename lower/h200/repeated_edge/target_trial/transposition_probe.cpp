// Measure exact cross-task transpositions in the bounded fixed-prefix DFS.
// Keys include all physical sites, last move and remaining budget.
#define main target_trial_original_main
#include "search.cu"
#undef main
#include <array>
#include <unordered_set>
#include <algorithm>
#include <chrono>
#include <iostream>
struct Key {
 std::array<B,60> s; B last,remaining;
 bool operator==(const Key& x) const {return s==x.s&&last==x.last&&remaining==x.remaining;}
};
struct Hash {
 size_t operator()(const Key& k) const {
  uint64_t h=1469598103934665603ull;
  for(B x:k.s){h^=x;h*=1099511628211ull;}
  h^=unsigned(k.last)*32+unsigned(k.remaining);h*=1099511628211ull;
  return h^(h>>32);
 }
};
struct Counts {uint64_t visits=0,unique=0;};
void walk(const Tables& t,const B* state,int ci,int last,int rem,
          std::unordered_set<Key,Hash>& seen,std::array<Counts,9>& counts) {
 Key k;std::copy_n(state,60,k.s.begin());k.last=last;k.remaining=rem;
 auto& c=counts[rem];++c.visits;
 if(!seen.insert(k).second)return;
 ++c.unique;
 if(goal(&t,state)||!rem||t.dist[ci]>rem||edge_bound(&t,state)>rem)return;
 for(int m=0;m<16;m++) {
  if(last!=16&&!t.allow[16*last+m])continue;
  int nc=t.cm[ci][m];if(t.dist[nc]>rem-1)continue;
  B next[60];for(int i=0;i<60;i++)next[i]=state[t.moves[m][i]];
  walk(t,next,nc,m,rem-1,seen,counts);
 }
}
int main(int argc,char**argv)try {
 if(argc!=3)return 2;int stride=std::atoi(argv[2]);if(stride<1)return 2;
 FILE* f=std::fopen(argv[1],"rb");if(!f)return 3;
 Tables t;uint32_t n;if(std::fread(&t,sizeof(t),1,f)!=1||std::fread(&n,4,1,f)!=1||n>1000000)return 4;
 std::vector<Task> tasks(n);if(std::fread(tasks.data(),sizeof(Task),n,f)!=n||std::fgetc(f)!=EOF)return 4;std::fclose(f);
 std::unordered_set<Key,Hash> seen;std::array<Counts,9> counts{};int sampled=0;
 auto start=std::chrono::steady_clock::now();
 for(size_t i=0;i<n-16;i+=stride){auto x=tasks[i];if(x.corner>=11520||x.last>16||x.budget>8)return 5;walk(t,x.state,x.corner,x.last,x.budget,seen,counts);sampled++;}
 std::cout<<"{\"tasks\":"<<sampled<<",\"seconds\":"<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<",\"keys\":"<<seen.size()<<",\"by_remaining\":[";
 for(int i=0;i<9;i++){if(i)std::cout<<",";std::cout<<"{\"remaining\":"<<i<<",\"visits\":"<<counts[i].visits<<",\"unique\":"<<counts[i].unique<<"}";}
 std::cout<<"]}\n";return 0;
}catch(...){return 1;}
