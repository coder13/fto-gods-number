// Bipartite coset graph for the two edge-only checkerboard groups.
// Vertices are g H_A and g H_B for even permutations g of 12 edges.
// The rank encodes three oriented triples. The last triple's orientation
// follows from even parity. Each H is four independent 3-cycles.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <chrono>
#include <iostream>
#include <fstream>
using P=std::array<uint8_t,12>;
constexpr int N=2956800;
static uint8_t comb[4096][4096];
static uint8_t dista[2][N];
static int b[2][4][3];
static P hs[2][81], moves[16], goals[12];
static int pop(int x){return __builtin_popcount((unsigned)x);}
static int bit(int x){return __builtin_ctz((unsigned)x);}
static P mul(const P&a,const P&c){P p;for(int i=0;i<12;i++)p[i]=a[c[i]];return p;}
static P id(){P p;for(int i=0;i<12;i++)p[i]=i;return p;}
static uint64_t pack(const P&p,int s){uint64_t v=(uint64_t)s<<48;for(int i=0;i<12;i++)v|=(uint64_t)p[i]<<(4*i);return v;}
static P unpack(uint64_t v){P p;for(int i=0;i<12;i++)p[i]=(v>>(4*i))&15;return p;}
static int rankc(const P&p,int s){
 int rem=4095,r=0,o=0;
 for(int j=0;j<3;j++){
  int a=p[b[s][j][0]],c=p[b[s][j][1]],d=p[b[s][j][2]];
  int m=(1<<a)|(1<<c)|(1<<d);
  r=r*(j==0?1:j==1?84:20)+comb[rem][m];
  o|=((a>c)^(a>d)^(c>d))<<j; rem^=m;
 }
 return r*8+o;
}
static void setup(){
 for(int rem=1;rem<4096;rem++)if(pop(rem)==12||pop(rem)==9||pop(rem)==6){
  int rank=0;
  for(int c=0;c<12;c++)if(rem>>c&1)
   for(int d=c+1;d<12;d++)if(rem>>d&1)
    for(int e=d+1;e<12;e++)if(rem>>e&1)comb[rem][(1<<c)|(1<<d)|(1<<e)]=rank++;
 }
 int faces[2][4]={{0,1,2,5},{3,4,6,7}};
 for(int s=0;s<2;s++){
  for(int j=0;j<4;j++){
   int k=0;for(int i=0;i<12;i++)if(moves[faces[s][j]][i]!=i){if(k>=3)abort();b[s][j][k++]=i;}
   if(k!=3)abort();
  }
  for(int h=0;h<81;h++){
   P p=id();int n=h;
   for(int j=0;j<4;j++){int t=n%3;n/=3;for(int k=0;k<t;k++)p=mul(p,moves[faces[s][j]]);}
   hs[s][h]=p;
  }
 }
}
int main(int argc,char**argv){
 int limit=argc>1?atoi(argv[1]):0;
 for(auto &p:moves)for(auto &v:p){int n;std::cin>>n;v=n;}
 for(auto &p:goals)for(auto &v:p){int n;std::cin>>n;v=n;}
 if(!std::cin)return 1;
 setup();memset(dista,255,sizeof(dista));
 std::vector<uint64_t> queue;queue.reserve(limit?limit:2*N);
 for(auto &g:goals)for(int s=0;s<2;s++){int r=rankc(g,s);if(dista[s][r]==255){dista[s][r]=0;queue.push_back(pack(g,s));}}
 auto start=std::chrono::steady_clock::now();
 size_t head=0;uint64_t layers[100]={};int maxd=0;
 while(head<queue.size()&&(!limit||head<(size_t)limit)){
  uint64_t v=queue[head++];int s=v>>48;P p=unpack(v);int d=dista[s][rankc(p,s)];layers[d]++;maxd=std::max(maxd,d);
  for(const P &h:hs[s]){
   P q=mul(p,h);int r=rankc(q,1-s);
   if(dista[1-s][r]==255){dista[1-s][r]=d+1;queue.push_back(pack(q,1-s));}
  }
 }
 double sec=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
 std::cout<<"{\"processed\":"<<head<<",\"discovered\":"<<queue.size()<<",\"seconds\":"<<sec<<",\"max_processed_depth\":"<<maxd<<",\"layers\":[";
 for(int d=0;d<=maxd;d++){if(d)std::cout<<",";std::cout<<layers[d];}std::cout<<"]}"<<std::endl;
 if(limit)return 0;
 if(queue.size()!=2*N){std::cerr<<"incomplete "<<queue.size()<<std::endl;return 2;}
 uint64_t hist[100]={};int maxr=0;
 std::ofstream hard;
 if(argc>2)hard.open(argv[2],std::ios::binary);
 // Each element of A12 occurs exactly once as g*h for one A coset.
 for(uint64_t v:queue)if((v>>48)==0){
  P p=unpack(v);int da=dista[0][rankc(p,0)];
  for(const P &h:hs[0]){
   P q=mul(p,h);int db=dista[1][rankc(q,1)];
   int r=std::min(da,db)+1;hist[r]++;maxr=std::max(maxr,r);
   if(r==6&&hard.is_open())hard.write((const char*)q.data(),12);
  }
 }
 double total=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
 std::cout<<"{\"edge_hist_with_goal_at_1\":[";
 for(int d=1;d<=maxr;d++){if(d>1)std::cout<<",";std::cout<<hist[d];}
 std::cout<<"],\"total_seconds\":"<<total<<"}"<<std::endl;
}
