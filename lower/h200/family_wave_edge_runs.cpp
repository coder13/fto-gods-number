// Exact edge projection for alternating checkerboard runs, with unrestricted
// turns within each run. Rank only even permutations of 12 sites.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>
using P=std::array<uint8_t,12>;
constexpr uint32_t N=239500800;
void ck(bool x){if(!x)throw std::runtime_error("edge-run invariant");}
P mul(const P&a,const P&b){P c;for(int j=0;j<12;j++)c[j]=a[b[j]];return c;}
uint32_t rank_even(const P&p){
 static constexpr uint32_t w[10]={19958400,1814400,181440,20160,2520,360,60,12,3,1};
 uint32_t mask=4095,rank=0;
 for(int i=0;i<10;i++){
  unsigned v=p[i],bit=1u<<v;
  rank+=__builtin_popcount(mask&(bit-1))*w[i];mask^=bit;
 }
 return rank;
}
struct Bitmap{
 std::vector<uint64_t> v=std::vector<uint64_t>((N+63)/64);
 void put(uint32_t i){ck(i<N);v[i/64]|=1ull<<(i%64);}
 bool has(uint32_t i)const{ck(i<N);return (v[i/64]>>(i%64))&1;}
 uint64_t count()const{uint64_t n=0;for(auto x:v)n+=__builtin_popcountll(x);return n;}
};
P group[2][81],frame[12];Bitmap *fixed,*rotated;
P inverse(P p){P q;for(int i=0;i<12;i++)q[p[i]]=i;return q;}
// Advance lexicographic order while tracking permutation parity.
void advance(P &p,int &par){
 int i=10;while(i>=0&&p[i]>=p[i+1])--i;ck(i>=0);
 int j=11;while(p[j]<=p[i])--j;
 std::swap(p[i],p[j]);std::reverse(p.begin()+i+1,p.end());
 par^=1^((11-i)/2&1);
}
void extend_runs(Bitmap &b){
 const Bitmap base=b;
 P raw;for(int i=0;i<12;i++)raw[i]=i;
 P back[162];for(int s=0;s<2;s++)for(int j=0;j<81;j++)back[81*s+j]=inverse(group[s][j]);
 int parity=0;
 for(uint32_t i=0;i<N;i++){
  P p=raw;if(parity)std::swap(p[10],p[11]);
  if(i%1000000==0)ck(rank_even(p)==i);
  if(!b.has(i)){
   for(auto h:back)if(base.has(rank_even(mul(p,h)))){b.put(i);break;}
  }
  if(i+1<N){advance(raw,parity);advance(raw,parity);}
 }
}
void visit(P p,int side,int left){
 if(!left){
  fixed->put(rank_even(p));
  for(auto f:frame)rotated->put(rank_even(mul(f,p)));
  return;
 }
 for(auto h:group[side])visit(mul(p,h),side^1,left-1);
}
int main(int argc,char**argv)try{
 ck(argc==3||argc==4);int max=std::stoi(argv[2]);ck(max>=1&&max<=6);
 std::ifstream f(argv[1]);ck(bool(f));
 auto read=[&](){P p;int mask=0,par=0;
  for(int i=0;i<12;i++){int v;ck(bool(f>>v)&&v>=0&&v<12&&!(mask&(1<<v)));
   p[i]=v;mask|=1<<v;for(int j=0;j<i;j++)par^=p[j]>v;}
  ck(!par);return p;};
 for(auto &g:group)for(auto &p:g)p=read();
 for(auto &p:frame)p=read();
 P id;for(int i=0;i<12;i++)id[i]=i;
 for(int k=1;k<=std::min(max,4);k++){
  Bitmap a,b;fixed=&a;rotated=&b;
  visit(id,0,k);visit(id,1,k);
  if(argc==4){
   for(auto row:{std::pair<const char*,Bitmap*>("fixed",&a),{"rotated",&b}}){
    std::ofstream out(std::string(argv[3])+"/"+row.first+std::to_string(k),std::ios::binary);
    out.write((const char*)row.second->v.data(),row.second->v.size()*sizeof(uint64_t));ck(bool(out));
   }
  }
  std::cout<<k<<" "<<a.count()<<" "<<b.count()<<" "<<N<<"\n"<<std::flush;
  if(k==4&&max>=5){
   // Both starts and all frames are already included in b. Right closure by
   // either side gives exactly the paths with at most five runs.
   extend_runs(b);
   std::cout<<5<<" "<<-1<<" "<<b.count()<<" "<<N<<"\n"<<std::flush;
   if(argc==4){std::ofstream out(std::string(argv[3])+"/rotated5",std::ios::binary);
    out.write((const char*)b.v.data(),b.v.size()*sizeof(uint64_t));ck(bool(out));}
   if(max==6){
    extend_runs(b);
    std::cout<<6<<" "<<-1<<" "<<b.count()<<" "<<N<<"\n"<<std::flush;
    if(argc==4){std::ofstream out(std::string(argv[3])+"/rotated6",std::ios::binary);
     out.write((const char*)b.v.data(),b.v.size()*sizeof(uint64_t));ck(bool(out));}
   }
  }
 }
 return 0;
}catch(const std::exception&e){std::cerr<<e.what()<<"\n";return 1;}
