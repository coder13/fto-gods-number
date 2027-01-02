// Full corners, one named edge and one three-site centre colour.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>
int main(int argc,char**argv){
 if(argc!=2)return 2;
 int es[16][12],cs[16][12],n;
 for(auto&r:es)for(int&x:r)std::cin>>x;
 for(auto&r:cs)for(int&x:r)std::cin>>x;
 std::cin>>n;if(n!=11520)return 3;
 std::vector<std::array<uint16_t,16>> ct(n);
 for(auto&r:ct)for(auto&x:r){int v;std::cin>>v;if(v<0||v>=n)return 4;x=v;}
 std::vector<int> masks;int rank[4096];std::fill(rank,rank+4096,-1);
 for(int x=0;x<4096;x++)if(__builtin_popcount((unsigned)x)==3){rank[x]=masks.size();masks.push_back(x);}
 if(masks.size()!=220)return 5;
 int et[12][16],mt[220][16];
 for(int m=0;m<16;m++){
  int inv[12];for(int j=0;j<12;j++)inv[es[m][j]]=j;
  for(int j=0;j<12;j++)et[j][m]=inv[j];
  for(int i=0;i<220;i++){int y=0;for(int j=0;j<12;j++)y|=((masks[i]>>cs[m][j])&1)<<j;
   if(rank[y]<0)return 6;mt[i][m]=rank[y];}
 }
 constexpr int K=12*220;std::vector<uint8_t>d(n*K,255);std::vector<uint32_t>q;q.reserve(n*K);
 int goals;std::cin>>goals;if(goals!=12)return 7;
 for(int i=0;i<goals;i++){int c,e,s;std::cin>>c>>e>>s;
  if(c<0||c>=n||e<0||e>=12||s<0||s>=4096||rank[s]<0)return 8;
  int v=c*K+e*220+rank[s];if(d[v]==255){d[v]=0;q.push_back(v);}}
 if(!std::cin)return 9;
 int diameter=0;
 for(size_t h=0;h<q.size();h++){uint32_t v=q[h];int c=v/K,e=(v%K)/220,s=v%220;
  diameter=std::max(diameter,int(d[v]));
  for(int m=0;m<16;m++){uint32_t u=ct[c][m]*K+et[e][m]*220+mt[s][m];
   if(d[u]==255){d[u]=d[v]+1;q.push_back(u);}}
 }
 std::ofstream out(argv[1],std::ios::binary);out.write((char*)d.data(),d.size());
 std::cerr<<"visited "<<q.size()<<"/"<<d.size()<<" diameter "<<diameter<<'\n';
 return out&&q.size()==d.size()?0:10;
}
