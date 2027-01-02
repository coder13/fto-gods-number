// One restricted B-turn propagation from ORW1, tested on sampled T_A shifts.
// All coordinates and transitions are read from ANC1 and REL1.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <random>
#include <vector>
using U=uint32_t;
constexpr U C=11520,E=81,H=C*E,M=369600,Q=37260,N=27*M;
constexpr U orb=3+24*16,pat=orb+27*82+12*E,cor=pat+58*Q;
constexpr U rankoff=cor+C*16+2*H,symoff=rankoff+(1<<24);
constexpr U ag[4]={14,8,2,4};
struct File {
 std::ifstream f;
 File(const char *p):f(p,std::ios::binary){assert(f);}
 template<class T> void read(T *v,size_t n){assert(bool(f.read((char*)v,n*sizeof(T))));}
 U word(){U x;read(&x,1);return x;}
};
U sub[E][E],emap[24][E],plus[E][E];
struct Tables {
 std::vector<U> a=std::vector<U>(symoff+24*M);
 std::vector<uint16_t> rel=std::vector<uint16_t>(C*C),cs=std::vector<uint16_t>(24*C);
 std::vector<uint8_t> dist=std::vector<uint8_t>(H);
 std::vector<U> color=std::vector<U>(M),root=std::vector<U>(27);
 Tables(const char *ap,const char *rp,const char *roots) {
  File f(ap);f.read(a.data(),a.size());assert(a[0]==0x414e4331);
  File g(rp);assert(g.word()==0x314c4552);g.read(cs.data(),cs.size());
  // REL1 stores corner symmetries in corner-major order.
  g.read(rel.data(),rel.size());g.read(dist.data(),H);
  File h(roots);h.read(root.data(),27);
  for(U b=0;b<(1<<24);b++) if(a[rankoff+b]<M) color[a[rankoff+b]]=b;
  for(U i=0;i<E;i++)for(U j=0;j<E;j++){
   U x=0,y=0;for(U p=1;p<E;p*=3){x+=((i/p%3+3-j/p%3)%3)*p;y+=((i/p%3+j/p%3)%3)*p;}
   sub[i][j]=x;plus[i][j]=y;
  }
  for(U k=0;k<24;k++)for(U e=0;e<E;e++){
   U x=0;
   for(U j=0;j<4;j++){
    U n=a[3+16*k+ag[j]],z=0;
    while(z<4 && (n&~1u)!=(ag[z]&~1u))z++;
    assert(z<4);x+=((e/(1u<<(0)) /* replaced below */),0u);
    U p=1;for(U s=0;s<j;s++)p*=3;
    U q=1;for(U s=0;s<z;s++)q*=3;
    x+=((e/p%3)*(1+(n!=ag[z]))%3)*q;
   }
   emap[k][e]=x;
  }
 }
 U next(U q,U m)const {return a[pat+58*q+42+m];}
 U rank(U b)const {U v=a[rankoff+b];assert(v<M);return v;}
 U sym(U k,U v)const {return a[symoff+k*M+v];}
 U csy(U c,U k)const {return cs[24*c+k];}
 U cycle(U c,U m,U b)const {
  U h=a[cor+16*c+m],i=(h>>16)&31,j=(h>>21)&31,k=h>>26;
  U x=b>>i,y=b>>j,z=b>>k;
  return b^(((x^y)&3)<<i)^(((y^z)&3)<<j)^(((z^x)&3)<<k);
 }
 U cost(const std::vector<U>& row,U e,U c,U ceiling)const {
  U best=ceiling+1;
  for(U s:row) {
   U d=s>>20,h=s&0xfffff;
   if(d>=best)continue;
   U r=rel[(h%C)*C+c],v=d+dist[r*E+sub[e][h/C]];
   if(v<best)best=v;
  }
  return best;
 }
};
struct Trace {
 File f;std::vector<U> off=std::vector<U>(N);
 Trace(const char *p):f(p){
  assert(f.word()==0x3157524f&&f.word()==N&&f.word()==96&&f.word()==16);
  U buf[288];
  for(U i=0;i<N;i++){
   auto pos=f.f.tellg();assert(pos>=0&&uint64_t(pos)<(1ull<<32));off[i]=U(pos);
   U n=f.word();assert(n<=96);f.read(buf,3*n);
  }
 }
 std::vector<U> row(U i,U v){
  f.f.seekg(off[i*M+v]);assert(f.f);U n=f.word(),buf[288];assert(n<=96);
  f.read(buf,3*n);std::vector<U> r;for(U j=0;j<n;j++)r.push_back(buf[3*j]);return r;
 }
};
int main(int argc,char **argv){
 assert(argc==5);Tables t(argv[1],argv[2],argv[3]);Trace tr(argv[4]);
 std::mt19937 rng(293102);constexpr U samples=256;
 for(U i=0;i<27;i++) {
  U q0=t.root[i],qs[E];
  for(U e=0;e<E;e++){
   U q=q0;
   for(U j=0,p=1;j<4;j++,p*=3)for(U z=0;z<e/p%3;z++)q=t.next(q,ag[j])&65535;
   qs[e]=q;
  }
  U v=rng()%M;auto base=tr.row(i,v);
  U before[3]{},after[3]{},legal=0;
  for(U n=0;n<samples;n++){
   U e=rng()%E,c=rng()%C;
   U bc=t.cost(base,e,c,22),best=bc;
   if(bc<=20){for(U b=20;b<=22;b++){before[b-20]++;after[b-20]++;}continue;}
   for(U m=0;m<16;m++)if(t.a[1]>>m&1){
    U dst=t.next(qs[e],m);if(dst==0xffffffff)continue;
    U q=dst&65535,head=t.a[pat+58*q],j=0,shape=head>>8;
    U way=t.a[pat+58*q+1+j],k=way>>8,shift=way&255;
    U cm=t.a[cor+16*c+m]&65535;
    U vv=t.sym(k,t.rank(t.cycle(c,m,t.color[v])));
    auto row=tr.row(shape,vv);
    U nc=t.csy(cm,k),val=1+t.cost(row,shift,nc,21);
    best=std::min(best,val);legal++;
    if(best<=20)break;
   }
   for(U b=20;b<=22;b++){before[b-20]+=bc<=b;after[b-20]+=best<=b;}
  }
  std::cout<<"shape "<<i<<" v "<<v<<" samples "<<samples<<" legal trials "<<legal<<" covered 20/21/22";
  for(U j=0;j<3;j++)std::cout<<" "<<before[j]<<"->"<<after[j];std::cout<<"\n";
 }
}
