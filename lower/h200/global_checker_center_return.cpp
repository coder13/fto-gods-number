// Count normalized half-route pairs with equal centre projections.
// Input is generated and checked by global_checker_center_return.py.
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <unordered_map>
using namespace std;
using U=uint64_t;
using Row=array<int,24>;
array<Row,16> perm;
array<array<int,16>,16> allow_;
array<array<array<U,256>,6>,16> lut;
int leftDepth,rightDepth;
U advance_(U s,int m) {
 U t=0;
 for(int j=0;j<6;j++) t |= lut[m][j][(s>>(8*j))&255];
 return t;
}
unordered_map<U,U> small;
void collect(U s,int last,int d) {
 ++small[s];
 if(d==leftDepth)return;
 for(int m=0;m<16;m++) if(last==16||allow_[last][m])
  collect(advance_(s,m),m,d+1);
}
array<U,12> counts{};
int frame_;
void query(U s,int last,int d) {
 auto it=small.find(s);
 if(it!=small.end())counts[frame_]+=it->second;
 if(d==rightDepth)return;
 for(int m=0;m<16;m++)if(last==16||allow_[last][m])
  query(advance_(s,m),m,d+1);
}
int main(){
 cin>>leftDepth>>rightDepth;
 if(!cin||leftDepth<0||leftDepth>6||rightDepth<0||rightDepth>6)
  throw runtime_error("depth");
 for(auto &p:perm){
  array<int,24> seen{};
  for(int &x:p){cin>>x;if(!cin||x<0||x>=24||seen[x]++)throw runtime_error("permutation");}
 }
 for(auto &r:allow_)for(int &x:r){cin>>x;if(!cin||(x!=0&&x!=1))throw runtime_error("grammar");}
 for(int m=0;m<16;m++)for(int j=0;j<6;j++)for(int v=0;v<256;v++){
  U out=0;
  for(int k=0;k<24;k++)if(perm[m][k]/4==j)
   out |= U((v>>(2*(perm[m][k]%4)))&3)<<(2*k);
  lut[m][j][v]=out;
 }
 int n;cin>>n;if(!cin||n<1||n>12)throw runtime_error("frames");
 U goal;cin>>goal;if(!cin)throw runtime_error("goal");
 collect(goal,16,0);
 for(frame_=0;frame_<n;frame_++){
  U s;cin>>s;if(!cin)throw runtime_error("frame");query(s,16,0);
 }
 cout<<"{\"small_keys\":"<<small.size()<<",\"pairs_by_frame\":[";
 for(int i=0;i<n;i++){if(i)cout<<",";cout<<counts[i];}
 cout<<"]}\n";
}
