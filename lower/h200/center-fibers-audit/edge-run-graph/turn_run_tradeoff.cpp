// Lexicographic edge-only distance: physical turns first, checkerboard runs second.
// Meet in the middle through five turns from each endpoint.
#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <unordered_map>
#include <vector>
using P=std::array<uint8_t,12>;
P mul(const P&a,const P&b){P p;for(int i=0;i<12;i++)p[i]=a[b[i]];return p;}
uint64_t pack(const P&a){uint64_t x=0;for(int i=0;i<12;i++)x|=(uint64_t)a[i]<<(4*i);return x;}
P unpack(uint64_t x){P p;for(int i=0;i<12;i++)p[i]=(x>>(4*i))&15;return p;}
struct R{uint64_t parent;uint8_t depth,runs,move;};
using Map=std::unordered_map<uint64_t,R>;
int board(int m){int f=m%8;return (f==0||f==1||f==2||f==5)?0:1;}
Map bfs(const std::vector<P>&roots,const P *moves){
 Map seen;seen.reserve(3000000);std::vector<uint64_t> q;
 for(auto &p:roots){uint64_t k=(pack(p)<<2)|2;if(seen.emplace(k,R{0,0,0,255}).second)q.push_back(k);}
 for(size_t i=0;i<q.size();i++){
  uint64_t k=q[i];R r=seen.at(k);if(r.depth==5)continue;
  P p=unpack(k>>2);int last=k&3;
  for(int m=0;m<16;m++){
   int s=board(m),d=r.depth+1,n=r.runs+(last!=s);
   uint64_t z=(pack(mul(p,moves[m]))<<2)|s;
   auto [it,ok]=seen.emplace(z,R{k,(uint8_t)d,(uint8_t)n,(uint8_t)m});
   if(ok)q.push_back(z);
   else if(it->second.depth==d&&n<it->second.runs)it->second=R{k,(uint8_t)d,(uint8_t)n,(uint8_t)m};
  }
 }
 return seen;
}
std::vector<int> to_root(uint64_t k,const Map&d){
 std::vector<int>w;
 while(d.at(k).depth){auto r=d.at(k);w.push_back(r.move^8);k=r.parent;}
 return w;
}
uint64_t root(uint64_t k,const Map&d){while(d.at(k).depth)k=d.at(k).parent;return k>>2;}
int main(){
 P moves[16],goals[12];int n;
 for(auto &p:moves)for(auto &v:p){int x;std::cin>>x;v=x;}
 for(auto &p:goals)for(auto &v:p){int x;std::cin>>x;v=x;}
 std::cin>>n;if(!std::cin||n!=4)return 1;
 std::vector<P> targets(n);
 for(auto &p:targets)for(auto &v:p){int x;std::cin>>x;v=x;}
 if(!std::cin)return 2;
 Map front=bfs(std::vector<P>(goals,goals+12),moves);
 std::cout<<"{\"forward_states\":"<<front.size()<<",\"rows\":[";
 for(int i=0;i<n;i++){
  Map back=bfs({targets[i]},moves);
  int bd=99,br=99;uint64_t fk=0,bk=0;
  for(auto &[k,b]:back)for(int s=0;s<3;s++){
   uint64_t akey=(k&~uint64_t(3))|s;auto it=front.find(akey);
   if(it==front.end())continue;
   R a=it->second;int d=a.depth+b.depth, r=a.runs+b.runs-(s==int(k&3)&&s!=2);
   if(d<bd||(d==bd&&r<br)){bd=d;br=r;fk=akey;bk=k;}
  }
  if(bd>10)return 3;
  auto a=to_root(fk,front),b=to_root(bk,back);std::vector<int>w;
  for(auto it=a.rbegin();it!=a.rend();it++)w.push_back(*it^8);
  w.insert(w.end(),b.begin(),b.end());
  int g=0;while(g<12&&pack(goals[g])!=root(fk,front))g++;
  if(g==12||int(w.size())!=bd)return 4;
  P p=goals[g];int runs=0,last=-1;
  for(int m:w){p=mul(p,moves[m]);if(board(m)!=last){runs++;last=board(m);}}
  if(p!=targets[i]||runs!=br)return 5;
  if(i)std::cout<<",";
  std::cout<<"{\"turns\":"<<bd<<",\"minimum_runs\":"<<br<<",\"goal\":"<<g<<",\"word\":[";
  for(size_t j=0;j<w.size();j++){if(j)std::cout<<",";std::cout<<w[j];}
  std::cout<<"]}";
 }
 std::cout<<"]}\n";
}
