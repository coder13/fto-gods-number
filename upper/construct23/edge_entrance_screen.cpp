// Shortest edge-projection entrance, one representative per projected state.
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <unordered_map>
#include <vector>
using namespace std;
using Key=uint64_t;
struct Node { Key key,word; unsigned char depth; };
int main(int argc,char**argv) {
 if(argc!=4)return 1;
 ifstream in(argv[1],ios::binary); unsigned char moves[16][60],sol[60];
 in.read((char*)moves,sizeof moves);in.read((char*)sol,60);if(!in)return 2;
 auto enc=[](const unsigned char*s){Key k=0;for(int i=0;i<12;i++)k|=Key(s[i]-24)<<(4*i);return k;};
 auto step=[&](Key k,int m){Key r=0;for(int i=0;i<12;i++)r|=((k>>(4*(moves[m][24+i]-24)))&15)<<(4*i);return r;};
 Key root=enc(sol+24);
 unordered_map<Key,Key> seen;seen.reserve(1000000);seen.emplace(root,0);
 vector<Node> q{{root,0,0}};
 for(size_t i=0;i<q.size();i++){
  Node a=q[i];if(a.depth==6)continue;
  for(int m=0;m<16;m++){
   Key k=step(a.key,m),w=a.word|(Key(m+1)<<(5*a.depth));
   if(seen.emplace(k,w).second)q.push_back({k,w,(unsigned char)(a.depth+1)});
  }
 }
 ifstream queries(argv[2],ios::binary);ofstream out(argv[3],ios::binary);
 Key k;uint64_t idx=0;
 while(queries.read((char*)&k,8)){
  auto it=seen.find(k);
  if(it!=seen.end()){out.write((char*)&idx,8);out.write((char*)&it->second,8);}
  idx++;
 }
 cerr<<"edge_states "<<seen.size()<<" queries "<<idx<<"\n";
 return out?0:3;
}
