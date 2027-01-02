// Exhaustively derive shortlex identities on labelled physical sites, then
// count words avoiding those identities. Hash tables compare full states.
#include <array>
#include <cstdint>
#include <iostream>
#include <fstream>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
using Perm=array<uint8_t,60>;
using Big=__uint128_t;
struct Hash {
    size_t operator()(const Perm& p) const {
        uint64_t h=14695981039346656037ull;
        for(auto x:p){h^=x;h*=1099511628211ull;}
        return h;
    }
};
struct Node { Perm p; uint32_t code; int last; };
Perm moves[16];
uint8_t allow[256];
vector<uint16_t> blocked[7];
void forbid(uint32_t code,int len) {
    if(len<2 || len>6)throw runtime_error("length");
    int m=code&15, prefix=(code>>4)&((1u<<(4*(len-1)))-1);
    blocked[len][prefix]|=uint16_t(1u<<m);
}
string scramble(uint32_t code) {
    const char* hex="0123456789abcdef";
    string out;
    while(code>1){out=hex[code&15]+out;code>>=4;}
    return out;
}
string dec(Big v) {
    if(!v)return "0";
    string s;while(v){s=char('0'+v%10)+s;v/=10;}return s;
}
vector<Big> count_words(int maxdepth,bool rules) {
    const int cap=1<<20, mask=cap-1;
    vector<Big> cur(cap),next(cap);
    cur[0]=1;
    vector<Big> counts{1};
    for(int depth=0;depth<maxdepth;depth++) {
        int states=1<<(4*min(depth,5));
        int width=1<<(4*min(depth,5));
        fill(next.begin(),next.end(),0);
        Big total=0;
        for(int s=0;s<states;s++)if(cur[s]){
            for(int m=0;m<16;m++){
                if(depth && !allow[16*(s&15)+m])continue;
                bool bad=false;
                if(rules)for(int k=2;k<=min(6,depth+1);k++){
                    int prefix=s&((1<<(4*(k-1)))-1);
                    if(blocked[k][prefix]&(1u<<m)){bad=true;break;}
                }
                if(bad)continue;
                next[((s<<4)|m)&mask]+=cur[s];
                total+=cur[s];
            }
        }
        cur.swap(next);counts.push_back(total);
    }
    return counts;
}
int main(int argc,char** argv){
    int depth=argc>1?stoi(argv[1]):6;
    if(depth<2||depth>6)throw runtime_error("depth");
    for(auto& p:moves)for(auto& v:p){int x;cin>>x;if(!cin||x<0||x>=60)throw runtime_error("move");v=x;}
    for(auto& v:allow){int x;cin>>x;if(!cin)throw runtime_error("allow");v=x;}
    for(int k=2;k<=6;k++)blocked[k].resize(1u<<(4*(k-1)));
    ofstream certificate;
    if(argc>2){certificate.open(argv[2]);if(!certificate)throw runtime_error("certificate");}
    Perm id;for(int i=0;i<60;i++)id[i]=i;
    unordered_map<Perm,uint32_t,Hash> seen;
    seen.emplace(id,1);
    vector<Node> cur{{id,1,-1}},next;
    uint64_t rules[7]={}, fresh[7]={1}, considered[7]={};
    // Face-first order agrees with the local normal grammar.
    for(int d=1;d<=depth;d++){
        next.clear();
        for(const auto& u:cur)for(int face=0;face<8;face++)for(int inv=0;inv<2;inv++){
            int m=face+8*inv;
            if(u.last>=0 && !allow[16*u.last+m])continue;
            considered[d]++;
            Perm p;for(int j=0;j<60;j++)p[j]=u.p[moves[m][j]];
            uint32_t code=(u.code<<4)|m;
            auto inserted=seen.emplace(p,code);
            if(!inserted.second){
                if(d>=2){
                    forbid(code,d);rules[d]++;
                    if(certificate.is_open())
                        certificate<<scramble(code)<<" "<<scramble(inserted.first->second)<<"\n";
                }
                else throw runtime_error("duplicate generator");
            }else{
                fresh[d]++;
                if(d<depth)next.push_back({p,code,m});
            }
        }
        cur.swap(next);
    }
    auto plain=count_words(23,false), pruned=count_words(23,true);
    cout<<"{\"depth\":"<<depth<<",\"rules_by_depth\":[";
    for(int i=0;i<=depth;i++){if(i)cout<<",";cout<<rules[i];}
    cout<<"],\"fresh_by_depth\":[";
    for(int i=0;i<=depth;i++){if(i)cout<<",";cout<<fresh[i];}
    cout<<"],\"normal_counts\":[";
    for(size_t i=0;i<plain.size();i++){if(i)cout<<",";cout<<"\""<<dec(plain[i])<<"\"";}
    cout<<"],\"pruned_counts\":[";
    for(size_t i=0;i<pruned.size();i++){if(i)cout<<",";cout<<"\""<<dec(pruned[i])<<"\"";}
    cout<<"]}\n";
}
