// CPU-only equivalence and timing for bounded target search gate changes.
#define main target_trial_original_main
#include "search.cu"
#undef main
#include <array>
#include <chrono>
#include <iostream>
struct Slot {uint64_t key=0;int value=0;};
static std::vector<Slot> cache(1u<<18);
int cached_edge(const Tables* t,const B* s) {
 uint64_t k=0;for(int i=24;i<36;i++)k=(k<<4)|unsigned(s[i]-24);
 size_t ix=((k*0x9e3779b97f4a7c15ull)>>(64-18));
 Slot& slot=cache[ix];if(slot.key==k)return slot.value;
 int v=edge_bound(t,s);slot={k,v};return v;
}
Result solve_mode(const Tables* t,const Task& task,uint32_t cap,int mode) {
 if(!mode)return solve(t,task,cap);
 Result r{};B states[9][60],last[9],next[9],path[8];uint16_t ci[9];
 for(int i=0;i<60;i++)states[0][i]=task.state[i];
 ci[0]=task.corner;last[0]=task.last;next[0]=0;int d=0;bool enter=true;
 while(d>=0) {
  if(enter) {
   if(r.nodes>=cap){r.status=1;return r;}++r.nodes;
   if((!(mode&1)||t->dist[ci[d]]==0)&&goal(t,states[d])){r.status=2;r.len=d;for(int j=0;j<d;j++)r.path[j]=path[j];return r;}
   if(d==task.budget||t->dist[ci[d]]>task.budget-d||
      ((mode&2)?cached_edge(t,states[d]):edge_bound(t,states[d]))>task.budget-d){--d;enter=false;continue;}
   next[d]=0;enter=false;
  }
  int m=next[d];while(m<16&&last[d]!=16&&!t->allow[16*last[d]+m])++m;
  if(m==16){--d;enter=false;continue;}next[d]=m+1;
  int c=t->cm[ci[d]][m];if(t->dist[c]>task.budget-d-1)continue;
  for(int i=0;i<60;i++)states[d+1][i]=states[d][t->moves[m][i]];
  path[d]=m;ci[d+1]=c;last[d+1]=m;++d;enter=true;
 }return r;
}
int main(int argc,char** argv)try {
 if(argc!=3)return 2;int stride=std::atoi(argv[2]);if(stride<1)return 2;
 FILE* f=std::fopen(argv[1],"rb");if(!f)return 3;Tables t;uint32_t n;
 if(std::fread(&t,sizeof(t),1,f)!=1||std::fread(&n,4,1,f)!=1||n>1000000)return 4;
 std::vector<Task> tasks(n);if(std::fread(tasks.data(),sizeof(Task),n,f)!=n||std::fgetc(f)!=EOF)return 4;std::fclose(f);
 std::vector<Result> ref;uint64_t nodes=0;
 std::cout<<"{\"runs\":[";int order[]={0,1,3,2,2,3,1,0};
 for(int run=0;run<8;run++) {
  int mode=order[run];std::fill(cache.begin(),cache.end(),Slot{});uint64_t count=0;
  auto start=std::chrono::steady_clock::now();size_t j=0;
  for(size_t i=0;i<n;i+=stride) {
   Task x=tasks[i];if(x.corner>=11520||x.last>16||x.budget>8)return 5;
   Result r=solve_mode(&t,x,20000,mode);count+=r.nodes;
   if(run==0)ref.push_back(r);
   else if(std::memcmp(&r,&ref[j],sizeof(r)))throw std::runtime_error("result mismatch");
   ++j;
  }
  double sec=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
  if(run)std::cout<<",";std::cout<<"{\"mode\":"<<mode<<",\"seconds\":"<<sec<<",\"nodes\":"<<count<<"}";
 }
 std::cout<<"]}\n";return 0;
}catch(const std::exception& e){std::fprintf(stderr,"%s\n",e.what());return 1;}
