// Meet in the middle on the body. Preserve the full corner key of each hit.
// This is a generator of positive words only. All hits are replayed in Python.
#include <algorithm>
#include <array>
#include <iostream>
#include <map>
#include <string>
#include <vector>
using namespace std;
using Row=array<unsigned char,60>;
using Word=unsigned;
Row solved,moveTable[16],color[60];
bool allowed[16][16];
struct Entry {uint64_t hash; Word w;};
vector<Entry> lefts;
constexpr int buckets=1<<22;
vector<unsigned> offsets(buckets+1);
unsigned bucket(uint64_t h){return (h*0x9e3779b97f4a7c15ULL)>>42;}
map<Row,string> best;
Row readRow(){
    Row r{};
    for(auto& x:r){int v; if(!(cin>>v) || v<0 || v>=60) throw runtime_error("bad row");x=v;}
    return r;
}
Row step(const Row& s,int m){
    Row t;
    for(int i=0;i<60;i++) t[i]=s[moveTable[m][i]];
    return t;
}
string word(Word w){
    string s;
    while(w>1){s.push_back("0123456789abcdef"[w&15]);w>>=4;}
    reverse(s.begin(),s.end());
    return s;
}
uint64_t hashBody(const Row& s){
    auto& c=color[s[24]];
    uint64_t h=0;
    for(int i=24;i<60;i++) h=31*h+c[s[i]];
    return h;
}
template<bool left> void visit(const Row& s,int depth,Word w){
    uint64_t h=hashBody(s);
    if(left) lefts.push_back({h,w});
    else {
        unsigned b=bucket(h);
        for(unsigned i=offsets[b];i<offsets[b+1];i++){
            const auto* it=&lefts[i];
            if(it->hash!=h) continue;
            if(w!=1 && !allowed[it->w&15][(w&15)^8]) continue;
            string text=word(it->w);
            Row x=solved;
            for(char c:text) x=step(x,c<='9'?c-'0':c-'a'+10);
            for(Word v=w;v>1;v>>=4){
                int m=(v&15)^8;
                text.push_back("0123456789abcdef"[m]);
                x=step(x,m);
            }
            const auto& c=color[x[24]]; for(auto& a:x) a=c[a];
            if(!equal(x.begin()+24,x.end(),solved.begin()+24)) continue;
            auto& old=best[x];
            if(old.empty() || old.size()>text.size()) old=text;
        }
    }
    if(depth) for(int m=0;m<16;m++)
        if(w==1 || allowed[w&15][m]) visit<left>(step(s,m),depth-1,(w<<4)|m);
}
int main(){
    solved=readRow();
    for(auto& m:moveTable)m=readRow();
    for(int i=0;i<12;i++){auto c=readRow();auto pos=find(c.begin(),c.end(),24); if(pos==c.end()) return 1; color[pos-c.begin()]=c;}
    for(auto& a:allowed)for(auto& b:a)cin>>b;
    if(!cin)return 1;
    visit<true>(step(solved,0),6,16);
    for(const auto& item:lefts) ++offsets[bucket(item.hash)+1];
    for(int i=1;i<=buckets;i++) offsets[i]+=offsets[i-1];
    vector<Entry> ordered(lefts.size());
    auto fill=offsets;
    for(const auto& item:lefts) ordered[fill[bucket(item.hash)]++]=item;
    lefts.swap(ordered);
    ordered.clear();ordered.shrink_to_fit();
    visit<false>(solved,7,1);
    for(auto& p:best) cout<<p.second<<'\n';
}
