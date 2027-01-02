// Count locally canonical move words ending at each named center projection.
// Counts are upper bounds on distinct full states in a fixed-frame slice.
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
using B=uint8_t;using U=uint32_t;using W=unsigned __int128;
constexpr U P=369600,D=22;
string decimal(W x){
    if(!x)return "0";string s;while(x){s=char('0'+x%10)+s;x/=10;}return s;
}
template<class T>vector<T> read(const char* path){
    ifstream f(path,ios::binary|ios::ate);auto n=f.tellg();
    if(n<0||size_t(n)%sizeof(T))throw runtime_error("size");
    vector<T> a(size_t(n)/sizeof(T));f.seekg(0);f.read((char*)a.data(),n);
    if(!f)throw runtime_error("read");return a;
}
int main(int argc,char**argv)try{
    if(argc!=3)throw runtime_error("codes.bin input.bin");
    auto codes=read<U>(argv[1]);auto input=read<B>(argv[2]);
    if(codes.size()!=P||input.size()<4)throw runtime_error("dimensions");
    size_t at=0;auto get=[&](){U v=0;for(U j=0;j<4;j++)v|=U(input.at(at++))<<(8*j);return v;};
    U ng=get();vector<U> goals(ng);for(auto& g:goals){g=get();if(g>=P)throw runtime_error("goal");}
    array<U,26> targets;for(auto& t:targets){t=get();if(t>=P)throw runtime_error("target");}
    bool allow[8][8];for(U i=0;i<8;i++)for(U j=0;j<8;j++)allow[i][j]=input.at(at++);
    array<array<B,12>,16> moves;for(auto& m:moves)for(auto& b:m)b=input.at(at++);
    if(at!=input.size())throw runtime_error("trailing");
    vector<U> rank(1<<24,UINT32_MAX);
    for(U i=0;i<P;i++)rank[codes[i]]=i;
    vector<array<U,16>> next(P);
    for(U i=0;i<P;i++)for(U m=0;m<16;m++){
        U out=0;for(U j=0;j<12;j++)out|=((codes[i]>>(2*moves[m][j]))&3)<<(2*j);
        U k=rank[out];if(k>=P)throw runtime_error("transition");next[i][m]=k;
    }
    vector<array<W,8>> cur(P),nxt(P);
    array<W,26> cumulative{},level{};
    vector<W> all(P);
    for(U g:goals)all[g]++;
    constexpr W population=W(239500800)*369600*11520;
    struct Stat{W min,max,total;U enough;};
    array<Stat,D+1> stats{};
    auto summarize=[&](){
        Stat s{~W(0),0,0,0};
        for(W v:all){if(v<s.min)s.min=v;if(v>s.max)s.max=v;s.total+=v;s.enough+=v>=population;}
        return s;
    };
    stats[0]=summarize();
    for(U g:goals)for(U i=0;i<targets.size();i++)if(g==targets[i])level[i]++;
    cumulative=level;
    cout<<"{\"scope\":\"Upper bounds from all words with no consecutive same face "
          "and no adjacent commuting faces in descending order. Counts include duplicate states.\","
          "\"goal_frames\":"<<ng<<",\"targets\":[";
    array<vector<W>,26> counts;
    for(U i=0;i<26;i++)counts[i].push_back(cumulative[i]);
    // The first move has no predecessor.
    for(U g:goals)for(U m=0;m<16;m++)cur[next[g][m]][m%8]++;
    for(U d=1;d<=D;d++){
        for(U i=0;i<P;i++)for(W v:cur[i])all[i]+=v;
        stats[d]=summarize();
        for(U i=0;i<26;i++){
            W n=0;for(W v:cur[targets[i]])n+=v;
            cumulative[i]+=n;counts[i].push_back(cumulative[i]);
        }
        if(d==D)break;
        for(auto& a:nxt)a.fill(0);
        for(U i=0;i<P;i++){
            array<W,8> a{};
            for(U f=0;f<8;f++)for(U prev=0;prev<8;prev++)if(allow[prev][f])a[f]+=cur[i][prev];
            for(U m=0;m<16;m++)nxt[next[i][m]][m%8]+=a[m%8];
        }
        cur.swap(nxt);
    }
    for(U i=0;i<26;i++){
        cout<<(i?",":"")<<"{\"target_index\":"<<i<<",\"cumulative_words\":[";
        for(U d=0;d<=D;d++)cout<<(d?",":"")<<"\""<<decimal(counts[i][d])<<"\"";
        cout<<"]}";
    }
    cout<<"],\"slice_population\":\""<<decimal(population)<<"\",\"all_palettes\":[";
    for(U d=0;d<=D;d++){
        auto s=stats[d];
        cout<<(d?",":"")<<"{\"depth\":"<<d<<",\"min_words\":\""<<decimal(s.min)
            <<"\",\"max_words\":\""<<decimal(s.max)<<"\",\"total_words\":\""<<decimal(s.total)
            <<"\",\"palettes_at_least_population\":"<<s.enough<<"}";
    }
    cout<<"]}\n";
}catch(const exception& e){cerr<<e.what()<<"\n";return 1;}
