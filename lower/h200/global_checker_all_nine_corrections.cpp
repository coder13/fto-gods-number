// Exact 4+5 join for all visible corner corrections at the solved body.
// Input: 16 moves, solved, and 12 goal frames (60 bytes each).
#include <array>
#include <cstdint>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
#include <cstdlib>
using namespace std;
using State=array<uint8_t,60>;
State moves[16],solved,frames[12];
State step(const State& s,int m){
 State t;for(int i=0;i<60;i++)t[i]=s[moves[m][i]];return t;
}
uint32_t append_(uint32_t w,int d,int m){return w|(uint32_t(m)<<(4*d));}
State undo(State s,uint32_t w,int d){
 for(int i=d-1;i>=0;i--)s=step(s,((w>>(4*i))&15)^8);
 return s;
}
string body(const State&s){return string((const char*)s.data()+24,36);}
struct Word {uint32_t w;uint8_t d;};
unordered_map<string,vector<Word>> base;
struct Result {int cost,frame;string word;};
unordered_map<string,Result> best; // key is goal frame followed by corner row
uint64_t matches=0, nodes=0;
array<uint64_t,12> match_by_frame{},node_by_frame{};
void build(State s,uint32_t w,int d,int last){
 base[body(s)].push_back({w,uint8_t(d)});
 if(d==4)return;
 for(int m=0;m<16;m++)if(last==16||last%8!=m%8)
  build(step(s,m),append_(w,d,m),d+1,m);
}
void visit(State s,int f,uint32_t u,int d,int last){
 ++nodes;++node_by_frame[f];
 auto it=base.find(body(s));
 if(it!=base.end())for(auto v:it->second){
  if(++matches>200000000ULL){cerr<<"match cap\n";exit(5);}
  ++match_by_frame[f];
  State x=undo(s,v.w,v.d);
  if(body(x)!=body(solved)){cerr<<"body error\n";exit(6);}
  string key(1,char(f));key.append((const char*)x.data(),24);
  int cost=d+v.d;
  auto old=best.find(key);
  if(old!=best.end()&&old->second.cost<=cost)continue;
  string w;
  for(int i=0;i<v.d;i++)w.push_back("0123456789abcdef"[(v.w>>(4*i))&15]);
  for(int i=d-1;i>=0;i--)w.push_back("0123456789abcdef"[((u>>(4*i))&15)^8]);
  State check=x;
  for(char c:w)check=step(check,c<='9'?c-'0':c-'a'+10);
  if(check!=frames[f]){cerr<<"replay error\n";exit(7);}
  best[key]={cost,f,w};
 }
 if(d==5)return;
 for(int m=0;m<16;m++)if(last==16||last%8!=m%8)
  visit(step(s,m),f,append_(u,d,m),d+1,m);
}
int main(){
 cin.read((char*)moves,sizeof(moves));cin.read((char*)&solved,sizeof(solved));
 cin.read((char*)frames,sizeof(frames));if(!cin||cin.peek()!=EOF)return 2;
 build(solved,0,0,16);
 for(int f=0;f<12;f++)visit(frames[f],f,0,0,16);
 for(auto const& kv:best){
  cout<<kv.second.frame<<" "<<kv.second.cost<<" ";
  const char* hex="0123456789abcdef";
  for(size_t i=1;i<kv.first.size();i++){
   auto b=(uint8_t)kv.first[i];cout<<hex[b>>4]<<hex[b&15];
  }
  cout<<" "<<(kv.second.word.empty()?"-":kv.second.word)<<"\n";
 }
 cerr<<"buckets "<<base.size()<<" nodes "<<nodes<<" matches "<<matches<<"\n";
 for(int f=0;f<12;f++)cerr<<f<<" "<<node_by_frame[f]<<" "<<match_by_frame[f]<<"\n";
}
