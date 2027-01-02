// Find exact minima of the edge-centre walk score for every edge orbit.
// Input prepared from the native model by pair_minimum.py. No GPU dependencies.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
using namespace std;
using Score = __int128_t;
using Row = array<int,12>;
constexpr Score INF = Score(1)<<119;
Score read_score() {
    string s;
    if (!(cin>>s) || s.size()>30 || s.find_first_not_of("0123456789")!=string::npos)
        throw runtime_error("invalid marginal");
    Score x=0;
    for (char c:s) x=x*10+c-'0';
    return x;
}
string decimal(Score n) {
    string s;
    do {s+=char('0'+n%10); n/=10;} while(n);
    reverse(s.begin(),s.end());
    return s;
}
Row sites[48], label[48][12];
Score marg[12][12][2][12][4];
struct Answer {Score score; uint64_t ties; uint32_t choices;};
int layer[256];
Answer assignment(const Row& e,int part) {
    Score cost[12][4]={};
    for(int i=0;i<12;i++)
        for(int j=0;j<12;j++)
            for(int k=0;k<4;k++) cost[j][k]+=marg[i][e[i]][part][j][k];
    // Four base-four digits count copies consumed. Every transition
    // increments one digit without carry and assigns the next site.
    Answer dp[256];
    dp[0]={0,1,0};
    for(int t=1;t<256;t++) {
        Answer best{INF,0,0};
        int j=layer[t]-1;
        for(int k=0;k<4;k++) if ((t>>(2*k))&3) {
            const auto& prev=dp[t-(1<<(2*k))];
            Score s=prev.score+cost[j][k];
            if(s<best.score) best={s,prev.ties,prev.choices|(uint32_t(k)<<(2*j))};
            else if(s==best.score) best.ties+=prev.ties;
        }
        dp[t]=best;
    }
    return dp[255];
}
int main(int argc,char** argv){
    const bool census=argc==2 && string(argv[1])=="--edge-census";
    for(int t=0;t<256;t++) for(int k=0;k<4;k++) layer[t]+=(t>>(2*k))&3;
    for(int h=0;h<48;h++){
        for(int& v:sites[h]) cin>>v;
        for(auto& l:label[h]) for(int& v:l) cin>>v;
    }
    if(!cin) throw runtime_error("incomplete actions");
    Row e{};
    iota(e.begin(),e.end(),0);
    for(int h=0;h<48;h++) {
        auto check=[&](Row r){sort(r.begin(),r.end()); if(r!=e) throw runtime_error("invalid action");};
        check(sites[h]);
        for(int x=0;x<12;x++) {
            check(label[h][x]);
            if(label[h][x][x]!=0) throw runtime_error("bad normalization");
        }
    }
    if(!census) for(auto& i:marg) for(auto& a:i) for(auto& part:a) for(auto& j:part)
        for(auto& x:j) x=read_score();
    uint64_t classes=0,population=0;
    do {
        // Each orbit has a representative with edge 0 at site 0.
        // Each of the 48 site actions admits a unique such label map.
        int stab=0;
        for(int h=0;h<48;h++) {
            auto& p=sites[h]; auto& c=label[h][e[p[0]]];
            int i=1;
            while(i<12 && c[e[p[i]]]==e[i]) ++i;
            if(i==12) ++stab;
            else if(c[e[p[i]]]<e[i]) {stab=0;break;}
        }
        if(!stab) continue;
        int inv=0;
        for(int i=1;i<12;i++) for(int j=1;j<i;j++) inv+=e[j]>e[i];
        if(inv%2) continue;
        if(576%stab) throw runtime_error("invalid stabilizer");
        ++classes;population+=576/stab;

        for(int x:e) cout<<"0123456789ab"[x];
        if(census){cout<<' '<<stab<<'\n';continue;}
        auto a=assignment(e,0), b=assignment(e,1);
        cout<<' '<<stab<<' '<<decimal(a.score+b.score)<<' '<<a.ties*b.ties
            <<' '<<a.choices<<' '<<b.choices<<'\n';
    } while(next_permutation(e.begin()+1,e.end()));
    if(classes!=416888 || population!=239500800) throw runtime_error("edge census mismatch");
}
