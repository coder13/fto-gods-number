// Exact six-edge projections to the nearest of the 12 goal frames.
#include <array>
#include <cstdint>
#include <cstdio>
#include <vector>
#include <algorithm>
using B=uint8_t;using E=std::array<int,6>;
int rank6(E e){int mask=0,r=0;for(int i=0;i<6;i++){int x=e[i];r=r*(12-i)+x-__builtin_popcount(unsigned(mask&((1<<x)-1)));mask|=1<<x;}return r;}
E decode(int r){int d[6];for(int i=5;i>=0;i--){d[i]=r%(12-i);r/=12-i;}int mask=4095;E e;for(int i=0;i<6;i++){int b=mask;for(int j=0;j<d[i];j++)b&=b-1;e[i]=__builtin_ctz(unsigned(b));mask^=1<<e[i];}return e;}
int main(int argc,char**argv){
 if(argc!=3)return 2;FILE*f=fopen(argv[1],"rb");if(!f)return 3;B m[16][60],goals[12][60];
 if(fread(m,sizeof(m),1,f)!=1||fseek(f,256+11520,SEEK_CUR)||fread(goals,sizeof(goals),1,f)!=1)return 4;
 fclose(f);int tr[16][12];for(int j=0;j<16;j++)for(int i=0;i<12;i++)tr[j][m[j][24+i]-24]=i;
 constexpr int N=665280;FILE*out=fopen(argv[2],"wb");if(!out)return 5;
 for(int side=0;side<2;side++){
  std::vector<B>d(N,255);std::vector<int> q;q.reserve(N);
  for(auto& g:goals){E e;for(int i=0;i<12;i++){int id=g[24+i]-24-side*6;if(id>=0&&id<6)e[id]=i;}
   int r=rank6(e);if(d[r]==255){d[r]=0;q.push_back(r);}}
  for(size_t n=0;n<q.size();n++){int r=q[n];E e=decode(r);
   for(int m=0;m<16;m++){E z;for(int i=0;i<6;i++)z[i]=tr[m][e[i]];int j=rank6(z);
    if(d[j]==255){d[j]=d[r]+1;q.push_back(j);}}}
  if(q.size()!=N||fwrite(d.data(),1,N,out)!=N)return 6;
 }
 return fclose(out)!=0;
}
