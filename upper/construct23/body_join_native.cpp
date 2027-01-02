// Projected meet join. Hash matches are candidates and MUST be checked in
// full by the caller. All integers in the output are little-endian uint64_t.
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <unordered_map>
#include <vector>
using namespace std;
using B = array<uint8_t,36>;
vector<B> read_blocks(const char* path) {
    ifstream f(path,ios::binary|ios::ate);
    if (!f) throw runtime_error("open input");
    auto n=f.tellg();
    if(n<0 || n%36) throw runtime_error("invalid input size");
    vector<B> v(size_t(n)/36);
    f.seekg(0); f.read(reinterpret_cast<char*>(v.data()),n);
    if(!f) throw runtime_error("read input");
    return v;
}
uint64_t hash_body(const B& a) {
    uint64_t h=14695981039346656037ull;
    for(auto x:a) {h^=x;h*=1099511628211ull;}
    return h;
}
B apply_path(const B& b,const B& p) {
    B o;
    for(int i=0;i<36;i++) o[i]=b[p[i]-24];
    return o;
}
int main(int argc,char**argv) {
    if(argc!=6) return 1;
    auto src=read_blocks(argv[1]), fwd=read_blocks(argv[2]);
    auto dst=read_blocks(argv[3]), rev=read_blocks(argv[4]);
    unordered_multimap<uint64_t,uint64_t> index;
    index.max_load_factor(0.85f);
    index.reserve(src.size()*fwd.size());
    for(size_t s=0;s<src.size();s++)
      for(size_t p=0;p<fwd.size();p++) {
        auto b=apply_path(src[s],fwd[p]);
        index.emplace(hash_body(b),(uint64_t(s)<<32)|p);
      }
    ofstream out(argv[5],ios::binary);
    uint64_t hits=0;
    for(size_t d=0;d<dst.size();d++)
      for(size_t p=0;p<rev.size();p++) {
        auto b=apply_path(dst[d],rev[p]);
        auto range=index.equal_range(hash_body(b));
        for(auto it=range.first;it!=range.second;++it) {
          uint64_t row[3]={it->second,uint64_t(d),uint64_t(p)};
          out.write(reinterpret_cast<char*>(row),sizeof(row)); hits++;
        }
      }
    cerr<<"indexed "<<index.size()<<" probes "<<dst.size()*rev.size()
        <<" hash_matches "<<hits<<"\n";
    return out ? 0 : 2;
}
