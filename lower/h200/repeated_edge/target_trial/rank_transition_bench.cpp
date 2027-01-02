// CPU experiment: carry six-edge projection ranks down DFS instead of reranking.
#define main target_trial_original_main
#include "search_corner_goal.cu"
#undef main
#include <array>
#include <chrono>
#include <iostream>
constexpr int ECount=665280;
using Six=std::array<int,6>;
int rank6(const Six& e){int mask=0,r=0;for(int i=0;i<6;i++){int x=e[i];r=r*(12-i)+x-popcount(unsigned(mask&((1<<x)-1)));mask|=1<<x;}return r;}
Six decode6(int r){int d[6];for(int i=5;i>=0;i--){d[i]=r%(12-i);r/=12-i;}int mask=4095;Six e;for(int i=0;i<6;i++){int b=mask;for(int j=0;j<d[i];j++)b&=b-1;e[i]=__builtin_ctz(unsigned(b));mask^=1<<e[i];}return e;}
std::array<int,2> ranks(const B* s){int pos[12];for(int i=0;i<12;i++)pos[s[24+i]-24]=i;std::array<int,2> r;for(int side=0;side<2;side++){Six e;for(int i=0;i<6;i++)e[i]=pos[side*6+i];r[side]=rank6(e);}return r;}
std::vector<std::array<uint32_t,16>> transitions(const Tables& t){
 int tr[16][12];for(int m=0;m<16;m++)for(int i=0;i<12;i++)tr[m][t.moves[m][24+i]-24]=i;
 std::vector<std::array<uint32_t,16>> out(ECount);
 for(int r=0;r<ECount;r++){Six e=decode6(r);if(rank6(e)!=r)throw std::runtime_error("rank inverse");for(int m=0;m<16;m++){Six z;for(int i=0;i<6;i++)z[i]=tr[m][e[i]];out[r][m]=rank6(z);}}
 return out;
}
Result solve_rank(const Tables* t,const Task& task,uint32_t cap,const std::vector<std::array<uint32_t,16>>& tr){
 Result r{};B states[9][60],last[9],next[9],path[8];uint16_t ci[9];int er[9][2];
 for(int i=0;i<60;i++)states[0][i]=task.state[i];
 auto initial=ranks(task.state);er[0][0]=initial[0];er[0][1]=initial[1];
 ci[0]=task.corner;last[0]=task.last;next[0]=0;int d=0;bool enter=true;
 while(d>=0){
  if(enter){
   if(r.nodes>=cap){r.status=1;return r;}++r.nodes;
   if(t->dist[ci[d]]==0&&goal(t,states[d])){r.status=2;r.len=d;for(int j=0;j<d;j++)r.path[j]=path[j];return r;}
   int rem=task.budget-d;
   if(!rem||t->dist[ci[d]]>rem||t->edgeDist[0][er[d][0]]>rem||t->edgeDist[1][er[d][1]]>rem){--d;enter=false;continue;}
   next[d]=0;enter=false;
  }
  int m=next[d];while(m<16&&last[d]!=16&&!t->allow[16*last[d]+m])++m;
  if(m==16){--d;enter=false;continue;}next[d]=m+1;
  int c=t->cm[ci[d]][m];if(t->dist[c]>task.budget-d-1)continue;
  for(int i=0;i<60;i++)states[d+1][i]=states[d][t->moves[m][i]];
  er[d+1][0]=tr[er[d][0]][m];er[d+1][1]=tr[er[d][1]][m];
  path[d]=m;ci[d+1]=c;last[d+1]=m;++d;enter=true;
 }return r;
}
int main(int argc,char** argv)try{
 if(argc!=2)return 2;FILE*f=std::fopen(argv[1],"rb");if(!f)return 3;Tables t;uint32_t n;
 if(std::fread(&t,sizeof(t),1,f)!=1||std::fread(&n,4,1,f)!=1||n>1000000)return 4;
 std::vector<Task> tasks(n);if(std::fread(tasks.data(),sizeof(Task),n,f)!=n||std::fgetc(f)!=EOF)return 4;std::fclose(f);
 auto start=std::chrono::steady_clock::now();auto tr=transitions(t);double setup=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
 std::vector<Result> ref(n);std::cout<<"{\"setup_seconds\":"<<setup<<",\"transition_bytes\":"<<tr.size()*sizeof(tr[0])<<",\"runs\":[";
 int order[]={0,1,1,0,0,1};
 for(int run=0;run<6;run++){
  int mode=order[run];uint64_t nodes=0;start=std::chrono::steady_clock::now();
  for(size_t i=0;i<n;i++){
   Task x=tasks[i];if(x.corner>=11520||x.last>16||x.budget>8)return 5;
   Result r=mode?solve_rank(&t,x,20000,tr):solve(&t,x,20000);nodes+=r.nodes;
   if(run==0)ref[i]=r;else if(std::memcmp(&r,&ref[i],sizeof(r)))throw std::runtime_error("result mismatch");
  }
  double sec=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
  if(run)std::cout<<",";std::cout<<"{\"mode\":"<<mode<<",\"seconds\":"<<sec<<",\"nodes\":"<<nodes<<"}";
 }std::cout<<"]}\n";return 0;
}catch(const std::exception& e){std::fprintf(stderr,"%s\n",e.what());return 1;}
