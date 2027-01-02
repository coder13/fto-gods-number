// Batch verifier for independently supplied native and physical move tables.
// Input records: native position (60), length (1), moves (23 padded bytes).
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
using Byte=uint8_t;
template<size_t N> using Row=std::array<Byte,N>;
template<class T> void read(std::istream& f,T& x) {
    if(!f.read(reinterpret_cast<char*>(&x),sizeof x)) throw std::runtime_error("short input");
}
template<size_t N> Row<N> applyMoveSites(const Row<N>& s,const Row<N>& p) {
    Row<N> t;
    for(size_t i=0;i<N;i++) t[i]=s[p[i]];
    return t;
}
int main(int argc,char**argv) try {
    if(argc!=3) throw std::runtime_error("tables records");
    std::ifstream table(argv[1],std::ios::binary), input(argv[2],std::ios::binary);
    if(!table||!input) throw std::runtime_error("open");
    std::array<Row<60>,16> moves;
    std::array<Row<72>,16> physical;
    std::array<Row<60>,12> goals;
    std::array<Row<72>,12> physicalGoals;
    for(auto& x:moves)read(table,x);
    for(auto& x:physical)read(table,x);
    for(auto& x:goals)read(table,x);
    for(auto& x:physicalGoals)read(table,x);
    // For each native site, its one or two physical sticker indices and
    // a lookup indexed by their colours. This also covers edge colour pairs.
    std::array<Row<2>,60> sites;
    std::array<Row<64>,60> values;
    for(auto& x:sites)read(table,x);
    for(auto& x:values)read(table,x);
    uint64_t count=0;
    while(input.peek()!=std::char_traits<char>::eof()) {
        Row<60> state; Byte n; Row<23> path;
        read(input,state);read(input,n);read(input,path);
        if(n>23)throw std::runtime_error("length");
        auto end=state;
        for(unsigned j=0;j<n;j++){
            if(path[j]>=16)throw std::runtime_error("move");
            end=applyMoveSites(end,moves[path[j]]);
        }
        auto it=std::find(goals.begin(),goals.end(),end);
        if(it==goals.end())throw std::runtime_error("native replay");
        size_t g=it-goals.begin();
        auto stickers=physicalGoals[g];
        for(unsigned j=n;j>0;j--) stickers=applyMoveSites(stickers,physical[path[j-1]^8]);
        for(size_t i=0;i<60;i++) {
            auto [a,b]=sites[i];
            if(stickers[a]>=8||stickers[b]>=8||
               values[i][8*stickers[a]+stickers[b]]!=state[i])
                throw std::runtime_error("physical projection");
        }
        for(unsigned j=0;j<n;j++) stickers=applyMoveSites(stickers,physical[path[j]]);
        if(stickers!=physicalGoals[g])throw std::runtime_error("physical replay");
        count++;
    }
    std::cout<<count<<"\n";
}catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}
