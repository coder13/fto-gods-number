// Search the saved 23- and 24-turn finishes for shorter internal segments.
// Input pullbacks come from the native Lean model. The hash is a bucket
// selector only. Compare the actual 60 sites before accepting any hit.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

namespace {
using P = std::array<uint8_t,60>;
using W = std::vector<int>;
using U = uint32_t;
P id, initial, move[16], frame[12], goal[12];
uint8_t allow[16][16];
int fix[36], conjugate[12][12][16];
void check(bool ok) {
    if (!ok) throw std::runtime_error("failed window invariant");
}
P join(const P& a,const P& b) {
    P p;
    for(int i=0;i<60;++i) p[i]=a[b[i]];
    return p;
}
P play(P x,const W& w) {
    for(int m:w) x=join(x,move[m]);
    return x;
}
void init(const char *path) {
    std::ifstream f(path,std::ios::binary);
    for(auto &m:move) f.read((char*)m.data(),60);
    for(auto &p:frame) f.read((char*)p.data(),60);
    f.read((char*)initial.data(),60);
    f.read((char*)allow,sizeof allow);
    check(f && f.peek()==EOF);
    std::iota(id.begin(),id.end(),0);
    std::fill(fix,fix+36,-1);
    for(int i=0;i<12;++i) {
        int edge=frame[i][24];
        check(edge>=24 && edge<36 && fix[edge]==-1);
        fix[edge]=i;
        goal[i]=join(initial,frame[i]);
    }
    // If U f = V g, the remaining moves on the V side change
    // coordinates by f g^-1. Find each renamed move by exact composition.
    for(int i=0;i<12;++i) for(int j=0;j<12;++j) {
        P inv;
        for(int k=0;k<60;++k) inv[frame[j][k]]=k;
        auto r=join(frame[i],inv);
        for(int m=0;m<16;++m) {
            int hit=-1;
            for(int n=0;n<16;++n) if(join(move[m],r)==join(r,move[n])) hit=n;
            check(hit>=0);
            conjugate[i][j][m]=hit;
        }
    }
}
int align(const P& p) {
    for(int i=24;i<36;++i) if(p[i]==24) return fix[i];
    throw std::runtime_error("missing edge");
}
// In this model every edge and every oriented corner is distinguishable.
// Comparing only selected slots here is safe because of the final replay.
constexpr U N=1<<23;
U bucket(const P& p,int r) {
    uint64_t h=0;
    for(int i=25;i<36;++i) h=(h<<4)|(p[frame[r][i]]-24);
    for(int i=0;i<4;++i) h=(h<<5)|p[frame[r][i]];
    h^=h>>29;
    h*=0x9e3779b97f4a7c15ULL;
    return h>>41;
}
struct Entry {
    U code, link;
    uint8_t depth, rot;
};
std::vector<Entry> entries;
U head[N];
void visit(const P& p,int last,int depth,U code) {
    int r=align(p);
    U k=bucket(p,r);
    entries.push_back({code,head[k],uint8_t(depth),uint8_t(r)});
    head[k]=U(entries.size());
    if(depth<6) for(int m=0;m<16;++m)
        if(!depth || allow[last][m]) visit(join(p,move[m]),m,depth+1,code|(U(m)<<(4*depth)));
}
std::string hex(const W& w) {
    std::string v;
    for(int m:w) v+="0123456789abcdef"[m];
    return v;
}
bool solved(const P& p) {
    return std::find(goal,goal+12,p)!=goal+12;
}
uint64_t lookups=0, solutions=0, tested=0;
// Return one witness for this endpoint. Test a single window only.
// Prefer the two phase boundaries, then the remaining internal windows.
bool scan(const P& x,const W& w,int d,int h,int row,int b) {
    int n=int(w.size());
    check((n==23||n==24)&&d>0&&h>=0&&d+h<=n);
    P trace[25];
    trace[0]=x;
    for(int i=0;i<n;++i) trace[i+1]=join(trace[i],move[w[i]]);
    check(solved(trace[n]));
    ++tested;
    for(bool crossing:{true,false}) for(int width:{7,8}) {
        for(int i=0;i+width<=n;++i) {
            int j=i+width;
            bool seam=(i<d && d<j)||(i<d+h && d+h<j);
            if(seam!=crossing) continue;
            P a=id;
            for(int k=i;k<j;++k) a=join(a,move[w[k]]);
            int r=align(a);
            auto match=join(trace[j],frame[r]);
            ++lookups;
            for(U e=head[bucket(a,r)];e;e=entries[e-1].link) {
                auto [code,link,len,t]=entries[e-1];
                if(n-width+len>22) continue;
                P v=id;
                for(int k=0;k<len;++k) v=join(v,move[(code>>(4*k))&15]);
                if(join(join(trace[i],v),frame[t])!=match) continue;
                W shortword(w.begin(),w.begin()+i);
                for(int k=0;k<len;++k) shortword.push_back((code>>(4*k))&15);
                for(int k=j;k<n;++k) shortword.push_back(conjugate[r][t][w[k]]);
                check(shortword.size()<=22 && solved(play(x,shortword)));
                bool universal=join(a,frame[r])==join(v,frame[t]);
                std::cout<<row<<'\t'<<b<<'\t'<<i<<'\t'<<width<<'\t'<<int(len)
                         <<'\t'<<r<<'\t'<<int(t)<<'\t'<<seam<<'\t'<<universal
                         <<'\t'<<hex(shortword)<<'\n';
                ++solutions;
                return true;
            }
        }
    }
    return false;
}
}
int main(int argc,char **argv) {
    check(argc==2);
    init(argv[1]);
    entries.reserve(6295329);
    visit(id,0,0,0);
    check(entries.size()==6295329);
    std::string line;
    int row=0;
    while(std::getline(std::cin,line)) {
        std::istringstream in(line);
        std::string state,hit;
        in>>state;
        check(state.size()==120);
        P x;
        for(int i=0;i<60;++i) x[i]=std::stoi(state.substr(2*i,2),nullptr,16);
        while(in>>hit) {
            std::replace(hit.begin(),hit.end(),':',' ');
            std::istringstream record(hit);
            int b,d,h,first;
            std::string text;
            record>>b>>d>>h>>first>>text;
            check(bool(record));
            W w;
            for(char c:text) w.push_back(std::stoi(std::string(1,c),nullptr,16));
            if(scan(x,w,d,h,row,b)) break;
        }
        ++row;
    }
    std::cerr<<"rows "<<row<<" paths "<<tested<<" windows "<<lookups
             <<" replacements "<<solutions<<'\n';
}
