// Experimental variant. Corner distance zero is necessary for every goal.
// Bounded fixed-prefix search. A cap is never an exclusion certificate.
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <stdexcept>
#ifdef __CUDACC__
#include <cuda_runtime.h>
#define HD __host__ __device__
#else
#define HD
#endif
using B=uint8_t;
struct Task { B state[60]; uint16_t corner; B last, budget; };
#pragma pack(push,1)
struct Result { uint32_t nodes; B status,len,path[8]; }; // 0 exhausted, 1 capped, 2 found
#pragma pack(pop)
struct Tables { B moves[16][60],allow[256],dist[11520],goals[12][60]; uint16_t cm[11520][16]; B edgeDist[2][665280]; };
HD bool goal(const Tables* t,const B* s) {
 for(int g=0;g<12;g++){int i=0;for(;i<60&&s[i]==t->goals[g][i];i++);if(i==60)return true;}return false;
}
HD int popcount(unsigned x) {
 x=x-((x>>1)&0x55555555u);
 x=(x&0x33333333u)+((x>>2)&0x33333333u);
 return int((((x+(x>>4))&0x0f0f0f0fu)*0x01010101u)>>24);
}
HD int edge_bound(const Tables* t,const B* s) {
 int pos[12];for(int i=0;i<12;i++)pos[s[24+i]-24]=i;
 int h=0;
 for(int side=0;side<2;side++){
  int mask=0,r=0;
  for(int i=0;i<6;i++){int x=pos[side*6+i];
   r=r*(12-i)+x-popcount(unsigned(mask&((1<<x)-1)));mask|=1<<x;}
  int v=t->edgeDist[side][r];if(v>h)h=v;
 }return h;
}
HD Result solve(const Tables* t,const Task& task,uint32_t cap) {
 Result r{};B states[9][60],last[9],next[9],path[8];uint16_t ci[9];
 for(int i=0;i<60;i++)states[0][i]=task.state[i];
 ci[0]=task.corner;last[0]=task.last;next[0]=0;int d=0;bool enter=true;
 while(d>=0) {
  if(enter) {
   if(r.nodes>=cap){r.status=1;return r;}++r.nodes;
   if(t->dist[ci[d]]==0 && goal(t,states[d])){r.status=2;r.len=d;for(int j=0;j<d;j++)r.path[j]=path[j];return r;}
   if(d==task.budget||t->dist[ci[d]]>task.budget-d||edge_bound(t,states[d])>task.budget-d){--d;enter=false;continue;}
   next[d]=0;enter=false;
  }
  int m=next[d];
  while(m<16 && last[d]!=16 && !t->allow[16*last[d]+m])++m;
  if(m==16){--d;enter=false;continue;}
  next[d]=m+1;
  int c=t->cm[ci[d]][m];
  if(t->dist[c]>task.budget-d-1)continue;
  for(int i=0;i<60;i++)states[d+1][i]=states[d][t->moves[m][i]];
  path[d]=m;ci[d+1]=c;last[d+1]=m;++d;enter=true;
 }
 return r;
}
#ifdef __CUDACC__
__global__ void kernel(const Tables* t,const Task* tasks,Result* out,int n,uint32_t cap){
 int i=blockIdx.x*blockDim.x+threadIdx.x;if(i<n)out[i]=solve(t,tasks[i],cap);
}
void ck(cudaError_t x){if(x!=cudaSuccess)throw std::runtime_error(cudaGetErrorString(x));}
#endif
int main(int argc,char** argv)try {
 if(argc!=4)return 2;uint32_t cap=std::strtoul(argv[3],nullptr,10);
 if(!cap)return 2;
 FILE* f=std::fopen(argv[1],"rb");if(!f)return 3;
 Tables t;if(std::fread(&t,sizeof(t),1,f)!=1)return 4;
 uint32_t n;if(std::fread(&n,4,1,f)!=1||n>1000000)return 4;
 std::vector<Task> tasks(n);if(std::fread(tasks.data(),sizeof(Task),n,f)!=n||std::fgetc(f)!=EOF)return 4;std::fclose(f);
 static_assert(sizeof(Task)==64 && sizeof(Result)==14,"wire layout");
 for(auto x:tasks)if(x.corner>=11520||x.last>16||x.budget>8)return 5;
 std::vector<Result> out(n);
#ifdef __CUDACC__
 Tables* dt;Task* dx;Result* dy;ck(cudaMalloc(&dt,sizeof(t)));ck(cudaMalloc(&dx,n*sizeof(Task)));ck(cudaMalloc(&dy,n*sizeof(Result)));
 ck(cudaMemcpy(dt,&t,sizeof(t),cudaMemcpyHostToDevice));ck(cudaMemcpy(dx,tasks.data(),n*sizeof(Task),cudaMemcpyHostToDevice));
 cudaEvent_t a,b;ck(cudaEventCreate(&a));ck(cudaEventCreate(&b));ck(cudaEventRecord(a));
 kernel<<<(n+63)/64,64>>>(dt,dx,dy,n,cap);ck(cudaGetLastError());ck(cudaEventRecord(b));ck(cudaEventSynchronize(b));float ms;ck(cudaEventElapsedTime(&ms,a,b));
 std::fprintf(stderr,"kernel_ms %.3f\n",ms);ck(cudaMemcpy(out.data(),dy,n*sizeof(Result),cudaMemcpyDeviceToHost));
 cudaFree(dt);cudaFree(dx);cudaFree(dy);cudaEventDestroy(a);cudaEventDestroy(b);
#else
 for(int i=0;i<n;i++)out[i]=solve(&t,tasks[i],cap);
#endif
 FILE* o=std::fopen(argv[2],"wb");if(!o)return 6;
 if(std::fwrite(out.data(),sizeof(Result),n,o)!=n||std::fclose(o))return 6;return 0;
}catch(const std::exception& e){std::fprintf(stderr,"%s\n",e.what());return 1;}
