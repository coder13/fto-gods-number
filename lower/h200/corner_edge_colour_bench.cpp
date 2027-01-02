// Bounded native DFS pruning probe for the two projected tables.
#include <array>
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <ctime>
#include <fstream>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
using S=std::array<uint8_t,60>;
template<class T>std::vector<T> read(const std::string&p){
 std::ifstream f(p,std::ios::binary|std::ios::ate);if(!f)throw std::runtime_error(p);
 auto n=f.tellg();if(n<0||n%sizeof(T))throw std::runtime_error("width");
 f.seekg(0);std::vector<T>v(size_t(n)/sizeof(T));f.read((char*)v.data(),n);
 if(!f)throw std::runtime_error("read");return v;
}
std::vector<uint8_t> edgeTable,cornerTable;
std::unordered_map<std::string,int> corners;
std::vector<std::array<uint16_t,16>> cornerMoves,cornerSyms;
std::vector<int> rank24(1<<24,-1);
std::vector<S> moves,syms;std::vector<std::array<uint8_t,12>> edgeSites,colourSites;
std::array<uint8_t,60> colour{};
std::array<uint8_t,256> allowMove{};
struct Start {S s;int last;};std::vector<Start> starts;
struct Result{std::array<uint64_t,4> nodes{};uint64_t checks=0;double seconds=0,cpu=0;};
S move_state(const S&s,const S&m){S t;for(int i=0;i<60;i++)t[i]=s[m[i]];return t;}
bool corner_reject(const S&s,int ci,int budget,int g){
 const S&p=syms[2*g],&c=syms[2*g+1];auto value=[&](int i){return c[s[p[i]]];};
 int mask=0,e=0;for(int j=0;j<12;j++){
  mask|=(value(colourSites[0][j])==36)<<j;
  if(value(24+j)==24)e=j;
 }
 int r=rank24[mask];if(r<0)throw std::runtime_error("colour rank");
 return cornerTable[(cornerSyms[ci][g]*12+e)*220+r]>budget;
}
bool reject(const S&s,int ci,int budget,int mode,uint64_t&checks){
 for(int g=0;g<16;g++){
  const S&p=syms[2*g],&c=syms[2*g+1];
  auto value=[&](int i){return c[s[p[i]]];};++checks;
  int a=-1,b=-1,code=0;
  for(int j=0;j<12;j++){
   int edge=value(24+j);if(edge==24)a=j;if(edge==25)b=j;
   code|=int(colour[value(edgeSites[0][j])])<<(2*j);
  }
  if(a<0||b<0||rank24[code]<0)throw std::runtime_error("projection");
  if(edgeTable[(a*11+b-(b>a))*369600+rank24[code]]>budget)return true;
 }
 if(mode==3&&budget<9)for(int g=0;g<16;g++)if(corner_reject(s,ci,budget,g))return true;
 if((mode==5&&budget==7)||(mode==6&&budget<=7))
  for(int g=0;g<16;g++)if(corner_reject(s,ci,budget,g))return true;
 return false;
}
void dfs(const S&s,int ci,int last,int depth,int mode,Result&r){
 r.nodes[depth-15]++;if(depth==18||reject(s,ci,23-depth,mode,r.checks))return;
 for(int m=0;m<16;m++)if(allowMove[16*last+m])
  dfs(move_state(s,moves[m]),mode?cornerMoves[ci][m]:0,m,depth+1,mode,r);
}
#ifndef FTO_CORNER_BENCH_LIBRARY
int main(int argc,char**argv){
 if(argc!=2)return 2;std::string d=argv[1];
 moves=read<S>(d+"/moves");syms=read<S>(d+"/syms");
 auto cr=read<std::array<uint8_t,24>>(d+"/corners");
 for(int i=0;i<(int)cr.size();i++)corners.emplace(std::string((char*)cr[i].data(),24),i);
 auto sites=read<std::array<uint8_t,12>>(d+"/sites");edgeSites={sites.at(0)};colourSites={sites.at(1)};
 colour=read<decltype(colour)>(d+"/colours").at(0);
 allowMove=read<decltype(allowMove)>(d+"/allow").at(0);
 edgeTable=read<uint8_t>(d+"/edge_center_pattern.bin");
 cornerTable=read<uint8_t>(d+"/corner_edge_colour_pattern.bin");
 auto input=read<std::array<uint8_t,61>>(d+"/starts");
 for(auto x:input){Start s;std::copy_n(x.begin(),60,s.s.begin());s.last=x[60];starts.push_back(s);}
 if(moves.size()!=16||syms.size()!=32||corners.size()!=11520||
    edgeTable.size()!=132*369600||cornerTable.size()!=11520*12*220)return 3;
 std::array<int,12> c={0,0,0,1,1,1,2,2,2,3,3,3};int i=0;
 do{int code=0;for(int j=0;j<12;j++)code|=c[j]<<(2*j);rank24[code]=i++;}
 while(std::next_permutation(c.begin(),c.end()));
 i=0;for(int m=0;m<4096;m++)if(__builtin_popcount((unsigned)m)==3)rank24[m]=i++;
 auto cornerRows=read<std::array<uint8_t,24>>(d+"/corners");
 cornerMoves.resize(11520);cornerSyms.resize(11520);
 for(int k=0;k<11520;k++)for(int m=0;m<16;m++){
  char buf[24];for(int j=0;j<24;j++)buf[j]=cornerRows[k][moves[m][j]];
  cornerMoves[k][m]=corners.at(std::string(buf,24));
  for(int j=0;j<24;j++)buf[j]=syms[2*m+1][cornerRows[k][syms[2*m][j]]];
  cornerSyms[k][m]=corners.at(std::string(buf,24));
 }
 std::cout<<"[";
 const int order[]={0,3,5,6,6,5,3,0,0,5,6,3};
 for(int j=0;j<12;j++){
  Result r;auto t=std::chrono::steady_clock::now();auto cpu=std::clock();
  for(auto& s:starts){int ci=order[j]?corners.at(std::string((char*)s.s.data(),24)):0;
   dfs(s.s,ci,s.last,15,order[j],r);}
  r.seconds=std::chrono::duration<double>(std::chrono::steady_clock::now()-t).count();
  r.cpu=double(std::clock()-cpu)/CLOCKS_PER_SEC;
  if(j)std::cout<<",";std::cout<<"{\"mode\":"<<order[j]<<",\"combined\":"<<(order[j]?"true":"false")
   <<",\"nodes\":["<<r.nodes[0]<<","<<r.nodes[1]<<","<<r.nodes[2]<<","<<r.nodes[3]
   <<"],\"checks\":"<<r.checks<<",\"seconds\":"<<r.seconds<<",\"cpu_seconds\":"<<r.cpu<<"}";
 }
 std::cout<<"]\n";
}
#endif
