// Targeted lookup of all frozen fibre witnesses at shortest-edge terminals.
// Identity frame, raw length budget, bounded full-colour DFS per target.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>
using B=uint8_t;using P=std::array<B,60>;using E=std::array<int,10>;
void need(bool x){if(!x)throw std::runtime_error("invalid input");}
template<class T>void rd(std::istream& f,T& x){need(bool(f.read((char*)&x,sizeof x)));}
std::string key(const B* p,int n){return std::string((const char*)p,n);}
int rank10(const E& e){int used=0,r=0;for(int i=0;i<10;i++){
 int x=e[i];r=r*(12-i)+x-__builtin_popcount(unsigned(used&((1<<x)-1)));used|=1<<x;}return r;}
E decode10(int r){E e;int d[10];for(int i=9;i>=0;i--){d[i]=r%(12-i);r/=12-i;}
 int bits=4095;for(int i=0;i<10;i++){int b=bits;for(int j=0;j<d[i];j++)b&=b-1;
 int x=__builtin_ctz(unsigned(b));e[i]=x;bits^=1<<x;}return e;}
struct Terminal{P z;uint64_t u;uint32_t t;B len,det;};
struct Hit{uint64_t u=0,key=0;uint32_t ci=0,bu=0,bv=0;B len=0,du=0,dv=0;bool found=false;};
int main(int argc,char**argv)try{
 need(argc==9);int cap=std::stoi(argv[8]);need(cap>0);
 std::ifstream meta(argv[1],std::ios::binary),df(argv[2],std::ios::binary),
  af(argv[3],std::ios::binary),bf(argv[4],std::ios::binary),in(argv[5],std::ios::binary);
 P solved;rd(meta,solved);std::array<P,16> moves;for(auto& m:moves)rd(meta,m);
 std::array<B,24> sites;rd(meta,sites);uint32_t nc;rd(meta,nc);need(nc==225);
 std::unordered_map<std::string,std::pair<uint32_t,B>> corners;
 for(uint32_t i=0;i<nc;i++){std::array<B,24> c;B n;rd(meta,c);rd(meta,n);
 need(corners.emplace(key(c.data(),24),std::make_pair(i,n)).second);}
 std::vector<B> dist(239500800);need(bool(df.read((char*)dist.data(),dist.size())));
 int tr[16][12];for(int m=0;m<16;m++)for(int j=0;j<12;j++)tr[m][moves[m][24+j]-24]=j;
 int label[2][256]{};for(int s=0;s<2;s++){std::array<B,12>a;
 for(int j=0;j<12;j++)a[j]=solved[sites[12*s+j]];
 std::sort(a.begin(),a.end());int k=0;for(int j=0;j<12;j++)if(!j||a[j]!=a[j-1])label[s][a[j]]=k++;need(k==4);}
 auto center=[&](const P& z){uint64_t c=0;for(int s=0;s<2;s++)for(int j=0;j<12;j++)
 c|=uint64_t(label[s][z[sites[12*s+j]]])<<(2*(12*s+j));return c;};
 std::vector<Terminal> ts;std::unordered_map<uint64_t,std::vector<size_t>> bykey;
 std::vector<bool> truncated;P x;uint32_t t=0;
 while(in.read((char*)x.data(),60)){
 E e;std::array<int,12> inv;int mask=0;
 for(int j=0;j<12;j++){int v=x[24+j]-24;need(v>=0&&v<12&&!(mask&(1<<v)));mask|=1<<v;inv[v]=j;}
 for(int j=0;j<10;j++)e[j]=inv[j];int r=rank10(e);
 std::unordered_set<std::string> seen;seen.reserve(cap);bool cut=false;int leaves=0;
 std::array<int,32> path;
 auto visit=[&](auto&& self,const P& y,int rank,int d)->void{
 if(cut)return;auto k=key(y.data(),60);if(seen.count(k))return;
 if((int)seen.size()>=cap){cut=true;return;}seen.insert(std::move(k));
 if(!dist[rank]){need(std::equal(y.begin()+24,y.begin()+36,solved.begin()+24));need(d<=16);
 uint64_t u=0;for(int j=0;j<d;j++)u|=uint64_t(path[d-1-j]^8)<<(4*j);
 bykey[center(y)].push_back(ts.size());ts.push_back({y,u,t,B(d),B(leaves++==0)});return;}
 E a=decode10(rank);
 for(int m=0;m<16;m++){E b;for(int j=0;j<10;j++)b[j]=tr[m][a[j]];int nr=rank10(b);
 if(int(dist[nr])+1!=dist[rank])continue;
 P z;for(int i=0;i<60;i++)z[i]=y[moves[m][i]];path[d]=m;self(self,z,nr,d+1);if(cut)return;}
 };
 visit(visit,x,r,0);truncated.push_back(cut);t++;
 }
 need(in.eof()&&in.gcount()==0);
 struct Flags{bool detbase=false,base=false,detall=false;Hit hit;};
 std::vector<Flags> flags(t);
 auto apply=[&](const P& z,uint32_t u,uint32_t v,B du,B dv,B cost,int len)->int{
 if(len+cost>23)return -1;
 std::array<B,24> p,c;for(int i=0;i<24;i++)p[i]=i;
 auto turn=[&](int m){auto old=p;for(int i=0;i<24;i++)p[i]=old[moves[m][i]];};
 for(int j=0;j<du;j++)turn((u>>(4*j))&15);
 for(int j=dv-1;j>=0;j--)turn(((v>>(4*j))&15)^8);
 for(int i=0;i<24;i++)c[p[i]]=z[i];
 auto it=corners.find(key(c.data(),24));
 if(it==corners.end()||len+cost+it->second.second>23)return -1;
 return it->second.first;
 };
 auto match=[&](uint64_t k,uint32_t u,uint32_t v,B du,B dv,int kind,B cost){
 auto it=bykey.find(k);if(it==bykey.end())return;
 for(size_t j:it->second){const auto& a=ts[j];auto& f=flags[a.t];

 int ci=apply(a.z,u,v,du,dv,cost,a.len);if(ci<0)continue;
 if(kind<2){f.base=true;if(a.det)f.detbase=true;}
 else {if(a.det)f.detall=true;if(!f.hit.found)f.hit={a.u,k,uint32_t(ci),u,v,a.len,du,dv,true};}
 }
 };
 uint64_t k;B cost;
 while(af.read((char*)&k,8)){rd(af,cost);if(bykey.count(k))match(k,0,0,0,0,0,cost);}
 need(af.eof()&&af.gcount()==0);
 uint32_t u,v;B du,dv;
 while(bf.read((char*)&k,8)){rd(bf,u);rd(bf,v);rd(bf,du);rd(bf,dv);
 if(bykey.count(k))match(k,u,v,du,dv,1,du+dv);}
 need(bf.eof()&&bf.gcount()==0);
 std::ifstream shards(argv[6],std::ios::binary);need(bool(shards));
 std::string dir;std::getline(shards,dir);
 for(int s=0;s<64;s++){
 std::ifstream f(dir+"/"+std::to_string(s)+".bin",std::ios::binary);need(bool(f));
 while(f.read((char*)&k,8)){rd(f,u);rd(f,v);rd(f,du);rd(f,dv);
 if(bykey.count(k))match(k,u,v,du,dv,2,du+dv);}
 need(f.eof()&&f.gcount()==0);
 }
 std::ofstream out(argv[7],std::ios::binary);need(bool(out));
 for(uint32_t i=0;i<t;i++){
 auto& f=flags[i];bool all=f.base||f.hit.found;bool det=f.detbase||f.detall;
 std::cout<<i<<" "<<truncated[i]<<" "<<f.detbase<<" "<<f.base<<" "<<det<<" "<<all<<"\n";
 if(!f.base&&f.hit.found){auto h=f.hit;
 out.write((char*)&i,4);out.write((char*)&h.ci,4);out.write((char*)&h.u,8);
 out.write((char*)&h.key,8);out.write((char*)&h.len,1);out.write((char*)&h.bu,4);
 out.write((char*)&h.bv,4);out.write((char*)&h.du,1);out.write((char*)&h.dv,1);}
 }
}catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}
