// Exact selected product: y = solved * inverse(w) * inverse(k).
// w is a normalized <=5-turn scramble, k a supplied body-preserving scramble.
// Input factors (symmetries only), puzzle tables, targets, output witnesses.
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>
using B=uint8_t;using P=std::array<B,60>;
struct G{P p,c;};
void need(bool x){if(!x)throw std::runtime_error("invalid input");}
template<class T>void read(std::istream& f,T& x){need(bool(f.read((char*)&x,sizeof x)));}
std::string key(const B* p,int n){return std::string((const char*)p,n);}
int main(int argc,char**argv)try{
 need(argc==5);
 std::ifstream f(argv[1],std::ios::binary),tab(argv[2],std::ios::binary),in(argv[3],std::ios::binary);
 std::ofstream out(argv[4],std::ios::binary);
 std::array<G,576> gs;for(auto& g:gs){read(f,g.p);read(f,g.c);}
 P solved;read(tab,solved);
 std::array<P,16> moves;for(auto& p:moves)read(tab,p);
 std::array<B,256> allow;read(tab,allow);
 uint32_t nk;read(tab,nk);need(nk>0&&nk<=11520);
 std::vector<P> loops(nk);std::vector<B> lens(nk);
 for(unsigned i=0;i<nk;i++){
   read(tab,loops[i]);read(tab,lens[i]);need(lens[i]<=23);
   for(int j=24;j<36;j++)need(loops[i][j]==j);
 }
 need(tab.peek()==EOF);
 std::unordered_map<std::string,uint32_t> routes;
 std::unordered_set<std::string> edges;
 auto walk=[&](auto&& self,const P& p,uint32_t code,int depth,int last)->void{
   P inv,st;
   for(int j=0;j<60;j++)inv[p[j]]=j;
   for(int j=0;j<60;j++)st[j]=solved[inv[j]];
   uint32_t val=code|uint32_t(depth)<<20;
   auto it=routes.find(key(st.data(),60));
   if(it==routes.end())routes.emplace(key(st.data(),60),val);
   else if((it->second>>20)>unsigned(depth))it->second=val;
   edges.insert(key(st.data()+24,12));
   if(depth==5)return;
   for(int m=0;m<16;m++)if(last<0||allow[16*last+m]){
     P q;for(int j=0;j<60;j++)q[j]=p[moves[m][j]];
     self(self,q,code|(uint32_t(m)<<(4*depth)),depth+1,m);
   }
 };
 P id;for(int j=0;j<60;j++)id[j]=j;
 walk(walk,id,0,0,-1);
 P x;uint32_t n=0;uint64_t eh=0,hits=0;
 while(in.read((char*)x.data(),60)){
   for(uint32_t g=0;g<576;g++){
     auto& a=gs[g];P y;
     for(int j=24;j<36;j++)y[j]=a.c[x[a.p[j]]];
     if(!edges.count(key(y.data()+24,12)))continue;
     eh++;
     for(int j=0;j<60;j++)y[j]=a.c[x[a.p[j]]];
     for(uint32_t k=0;k<nk;k++){
       P z;for(int j=0;j<60;j++)z[j]=y[loops[k][j]];
       auto it=routes.find(key(z.data(),60));
       if(it==routes.end()||lens[k]+(it->second>>20)>23)continue;
       uint32_t row[4]={n,g,k,it->second};
       out.write((char*)row,sizeof row);hits++;
     }
   }
   n++;
 }
 need(in.eof()&&in.gcount()==0&&bool(out));
 std::cerr<<"targets "<<n<<" routes "<<routes.size()<<" edges "<<edges.size()
          <<" aligned_edges "<<eh<<" matches "<<hits<<"\n";
}catch(const std::exception&e){std::cerr<<e.what()<<"\n";return 1;}
