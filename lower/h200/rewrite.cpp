// Positive-only corner search. For every cut of a supplied solution try
// alternate short words with the same edge action and the same centre
// colours at the cut. Keep the frame and derive the new corner row by
// inverse replay. The caller checks every output on physical stickers.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <unordered_set>
#include <vector>

namespace {
using State = std::array<uint8_t,60>;
using Word = std::string;
State turns[16], frames[12], id;
uint8_t allowed[256];
constexpr char hex[] = "0123456789abcdef";
int width;

void require(bool ok) {
    if (!ok) throw std::runtime_error("bad rewrite input or inconsistent replay");
}

State apply_turn(const State& state, const State& p) {
    State y;
    for (unsigned i=0; i<60; ++i) y[i]=state[p[i]];
    return y;
}

uint64_t edge_key(const State& p) {
    uint64_t key=0;
    for (int i=24; i<36; ++i) key=16*key+p[i]-24;
    return key;
}

struct Entry {
    uint64_t key;
    uint32_t index;
    uint32_t size;
};
struct Action {
    State p;
    uint32_t word;
};
std::vector<Action> actions;
std::vector<Entry> table;

void build(State p, uint32_t code, int prev, int size) {
    table.push_back({edge_key(p),uint32_t(actions.size()),uint32_t(size)});
    actions.push_back({p,code});
    if (size==width) return;
    for (int m=0; m<16; ++m)
        if (prev<0 || allowed[16*prev+m])
            build(apply_turn(p,turns[m]),code | (uint32_t(m)<<(4*size)),m,size+1);
}

struct Seed { int frame; Word word; };
int move_id(char c) {
    int m=c>='a' ? c-'a'+10 : c-'0';
    require(m>=0 && m<16 && hex[m]==c);
    return m;
}

void search(size_t count, size_t limit) {
    std::vector<Seed> queue;
    std::unordered_set<Word> known;
    for (size_t k=0; k<count; ++k) {
        int f;
        Word w;
        require(bool(std::cin>>f>>w) && f>=0 && f<12 && w.size()<=23);
        if (w=="-") w.clear();
        if (known.insert(w).second) queue.push_back({f,w});
    }
    const size_t initial=queue.size();
    for (size_t k=0; k<queue.size() && queue.size()-initial<limit; ++k) {
        const auto [frame,word]=queue[k];
        const int n=int(word.size());
        State s[24];
        s[n]=frames[frame];
        for (int i=n; i-->0;) s[i]=apply_turn(s[i+1],turns[move_id(word[i])^8]);
        for (int a=0; a<n; ++a) {
            State p=id;
            for (int b=a+1; b<=n && b<=a+width+1; ++b) {
                p=apply_turn(p,turns[move_id(word[b-1])]);
                auto key=edge_key(p);
                auto it=std::lower_bound(table.begin(),table.end(),key,
                    [](const Entry& e,uint64_t value){ return e.key<value; });
                for (; it!=table.end() && it->key==key && it->size<=unsigned(23-n+b-a); ++it) {
                    const auto& action=actions[it->index];
                    const auto& q=action.p;
                    int j=36;
                    while (j<60 && s[a][q[j]]==s[b][j]) ++j;
                    if (j!=60 || std::equal(p.begin(),p.begin()+24,q.begin())) continue;
                    Word v=word.substr(0,a);
                    for (unsigned t=0; t<it->size; ++t)
                        v.push_back(hex[(action.word>>(4*t))&15]);
                    v+=word.substr(b);
                    if (!known.insert(v).second) continue;
                    std::cout<<frame<<' '<<(v.empty()?"-":v)<<' '<<b-a<<' '<<it->size<<'\n';
                    queue.push_back({frame,v});
                    if (queue.size()-initial>=limit) return;
                }
            }
        }
    }
}
}

int main(int argc, char** argv) {
    require(argc==2);
    width=std::stoi(argv[1]);
    require(width>=1 && width<=6);
    for (unsigned i=0; i<60; ++i) id[i]=i;
    for (auto& rows : {std::make_pair(turns,16),std::make_pair(frames,12)}) {
        for (int j=0; j<rows.second; ++j) {
            auto& p=rows.first[j];
            for (auto& x:p) { unsigned v; require(bool(std::cin>>v) && v<60); x=v; }
            if (rows.first==turns) {
                auto test=p;
                std::sort(test.begin(),test.end());
                require(test==id);
            }
        }
    }
    for (auto& x:allowed) { unsigned v; require(bool(std::cin>>v) && v<=1); x=v; }
    const size_t capacities[]={1,17,225,2913,37665,490000,6310000};
    actions.reserve(capacities[width]);
    table.reserve(capacities[width]);
    build(id,0,-1,0);
    std::sort(table.begin(),table.end(),[](const Entry& a,const Entry& b){
        if (a.key!=b.key) return a.key<b.key;
        if (a.size!=b.size) return a.size<b.size;
        return a.index<b.index;
    });
    std::cout<<"ready "<<table.size()<<std::endl;
    size_t count,limit;
    while (std::cin>>count>>limit) {
        search(count,limit);
        std::cout<<"done"<<std::endl;
    }
}
