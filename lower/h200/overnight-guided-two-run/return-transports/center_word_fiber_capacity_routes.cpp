// Count graph-product normal forms ending at selected full center pairs.
//
// Four independent factors C3 x C3 correspond to opposite face pairs.
// The free product of these factors maps onto the actual move group. Every
// shortest physical word has a representative in this normal form, so the
// counts upper-bound distinct reachable full states in each center fiber.
//
// Memory is bounded by four packed 48-bit arrays over the 576-symmetry
// quotient. Every computed entry is range-checked before it is stored.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
using B=uint8_t;using U=uint32_t;using L=uint64_t;using W=unsigned __int128;
constexpr U N=369600, G=288, DEPTH=20;
constexpr L MASK48=(L(1)<<48)-1;
string decimal(W n){if(!n)return "0";string s;while(n){s=char('0'+n%10)+s;n/=10;}return s;}
vector<B> read(const char* path){
    ifstream f(path,ios::binary|ios::ate);auto n=f.tellg();
    if(n<0)throw runtime_error("open");
    vector<B>v(static_cast<size_t>(n));f.seekg(0);f.read((char*)v.data(),n);
    if(!f)throw runtime_error("read");return v;
}
U get32(const B*p){U v;memcpy(&v,p,4);return v;}
L get64(const B*p){L v;memcpy(&v,p,8);return v;}
struct Action{
    U src;array<array<array<U,256>,3>,2> lut{};
    Action(const B*p){
        src=p[0];if(src>1)throw runtime_error("side");
        for(U s=0;s<2;s++)for(U j=0;j<12;j++)for(U v=0;v<256;v++){
            U i=p[1+16*s+j];if(i>=12)throw runtime_error("site");
            U c=p[13+16*s+((v>>(2*(i%4)))&3)];
            if(c>=4)throw runtime_error("color");
            lut[s][i/4][v]|=c<<(2*j);
        }
    }
    U apply(U s,U v)const{return lut[s][0][v&255]|lut[s][1][(v>>8)&255]|lut[s][2][v>>16];}
};
vector<Action> actions(const vector<B>&v){
    if(v.size()%33)throw runtime_error("action size");
    vector<Action>a;a.reserve(v.size()/33);
    for(size_t i=0;i<v.size();i+=33)a.emplace_back(&v[i]);
    return a;
}
struct Packed{
    vector<B> data;
    explicit Packed(size_t n):data(n*6+8,0){}
    L get(U i)const{L v;memcpy(&v,&data[size_t(i)*6],8);return v&MASK48;}
    void set(U i,L v){if(v>MASK48)throw runtime_error("48-bit count overflow");
        memcpy(&data[size_t(i)*6],&v,6);}
};
int main(int argc,char**argv)try{
    if(argc!=7)throw runtime_error("codes group normal-moves goals queries output");
    auto start=chrono::steady_clock::now();
    auto elapsed=[&](){return chrono::duration<double>(chrono::steady_clock::now()-start).count();};
    auto cb=read(argv[1]),gb=read(argv[2]),move_bytes=read(argv[3]),fb=read(argv[4]),qb=read(argv[5]);
    auto group=actions(gb),moves=actions(move_bytes);
    if(cb.size()!=4*N||group.size()!=576||moves.size()!=32||fb.size()!=12*8||qb.size()%8)
        throw runtime_error("dimensions");
    vector<U>codes(N),rank(1<<24,UINT32_MAX);
    for(U i=0;i<N;i++){codes[i]=get32(&cb[4*i]);rank[codes[i]]=i;}
    auto rnk=[&](U code){U r=rank[code];if(r>=N)throw runtime_error("rank");return r;};

    // Side-preserving maps and a single representative of the swapping coset.
    vector<vector<U>> p0,p1;
    vector<U> swap01(N),swap10(N);
    W fixed=0;bool got_swap=false;
    for(const auto&g:group){
        if(!g.src){
            p0.emplace_back(N);p1.emplace_back(N);L f0=0,f1=0;
            for(U i=0;i<N;i++){
                U a=rnk(g.apply(0,codes[i])),b=rnk(g.apply(1,codes[i]));
                p0.back()[i]=a;p1.back()[i]=b;f0+=a==i;f1+=b==i;
            }
            fixed+=W(f0)*f1;
        }else{
            L f=0;
            for(U i=0;i<N;i++){
                U b=rnk(g.apply(1,codes[i])); // input side 0 -> output side 1
                U a=rnk(g.apply(0,codes[b]));
                f+=a==i;
                if(!got_swap){swap10[i]=b;swap01[i]=rnk(g.apply(0,codes[i]));}
            }
            fixed+=f;got_swap=true;
        }
    }
    if(p0.size()!=G||!got_swap||fixed%576)throw runtime_error("group");
    U orbit_count=U(fixed/576);
    vector<U> canon(N,UINT32_MAX),repidx(N,UINT32_MAX),reps;
    vector<vector<uint16_t>> maps(N);
    for(U g=0;g<G;g++)for(U i=0;i<N;i++){
        U x=p0[g][i];
        if(x<canon[i]){canon[i]=x;maps[i].clear();}
        if(x==canon[i])maps[i].push_back(g);
    }
    for(U i=0;i<N;i++){
        if(canon[canon[i]]!=canon[i])throw runtime_error("idempotence");
        if(canon[i]==i){repidx[i]=reps.size();reps.push_back(i);}
    }
    // Return a canonical sparse grid key. Both orientations are considered.
    auto grid=[&](U a,U b)->U{
        U a0=canon[a],b0=canon[swap01[b]],best=UINT32_MAX;
        if(a0<=b0)for(auto g:maps[a])best=min(best,p1[g][b]);
        if(b0<=a0)for(auto g:maps[swap01[b]])best=min(best,p1[g][swap10[a]]);
        return repidx[min(a0,b0)]*N+best;
    };
    L capacity=L(reps.size())*N;
    if(capacity>UINT32_MAX)throw runtime_error("grid capacity");
    vector<L>valid((capacity+63)/64,0);
    for(U ai=0;ai<reps.size();ai++)for(U b=0;b<N;b++){
        U k=ai*N+b;
        if(grid(reps[ai],b)==k)valid[k>>6]|=L(1)<<(k&63);
    }
    vector<U>prefix(valid.size()+1,0);
    for(size_t i=0;i<valid.size();i++)prefix[i+1]=prefix[i]+__builtin_popcountll(valid[i]);
    if(prefix.back()!=orbit_count)throw runtime_error("Burnside quotient");
    auto dense=[&](U k)->U{
        L bit=L(1)<<(k&63),w=valid[k>>6];
        if(!(w&bit))throw runtime_error("canonical grid");
        return prefix[k>>6]+__builtin_popcountll(w&(bit-1));
    };
    auto id=[&](U a,U b){return dense(grid(a,b));};
    auto orbit_size=[&](U a,U b)->U{
        U s=0;
        for(auto g:maps[a])s+=p1[g][b]==b;
        if(canon[swap01[b]]==a)
            for(auto g:maps[swap01[b]])s+=p1[g][swap10[a]]==b;
        if(!s||576%s)throw runtime_error("stabilizer");
        return 576/s;
    };
    vector<array<U,32>> ma(N),mb(N);
    for(U m=0;m<32;m++){
        if(moves[m].src)throw runtime_error("move side");
        for(U i=0;i<N;i++){
            ma[i][m]=rnk(moves[m].apply(0,codes[i]));
            mb[i][m]=rnk(moves[m].apply(1,codes[i]));
        }
    }
    vector<array<U,32>> ra(reps.size());
    for(U i=0;i<reps.size();i++)ra[i]=ma[reps[i]];
    // Twelve distinct goal center pairs form one orbit of size twelve.
    U goal=UINT32_MAX,goal_grid=UINT32_MAX;
    for(U i=0;i<12;i++){
        U a=get32(&fb[8*i]),b=get32(&fb[8*i+4]);
        U k=grid(a,b),v=dense(k);
        if(goal==UINT32_MAX){goal=v;goal_grid=k;}
        if(v!=goal)throw runtime_error("multiple goal orbits");
    }
    if(orbit_size(reps[goal_grid/N],goal_grid%N)!=12)throw runtime_error("goal orbit");
    vector<U> queries;
    for(size_t i=0;i<qb.size();i+=8){
        L k=get64(&qb[i]);queries.push_back(id(U(k>>19),U(k&((1<<19)-1))));
    }
    cerr<<"{\"stage\":\"indexed\",\"orbits\":"<<orbit_count
        <<",\"side_representatives\":"<<reps.size()<<",\"seconds\":"<<elapsed()<<"}\n";
#include "center_word_fiber_cumulative_body.inc"
    // Weighted sum over raw center pairs must equal 12 times the known
    // graph-product spherical count. This is an independent global check.
    W total=0;U di=0;
    uint64_t eligible=0,raw=0,maximum=0;
    array<uint64_t,577> sizes{};
    for(size_t w=0;w<valid.size();w++){
        L bits=valid[w];
        while(bits){
            U bit=__builtin_ctzll(bits),k=U(w*64+bit),a=reps[k/N],b=k%N;
            L count=hist[DEPTH%4].get(di++);
            U os=orbit_size(a,b);
            total+=W(count)*os;
            maximum=max(maximum,uint64_t(count));
            if(count>=2759049216000ULL){
                eligible++;raw+=os;sizes[os]++;
                cerr<<"{\"stage\":\"eligible\",\"a\":"<<a<<",\"b\":"<<b
                    <<",\"orbit_size\":"<<os<<",\"words\":"<<count<<"}\n";
            }
            bits&=bits-1;
        }
    }
    cerr<<"{\"stage\":\"capacity\",\"eligible_center_orbits\":"<<eligible
        <<",\"eligible_raw_pairs\":"<<raw<<",\"max_cumulative_words\":"<<maximum
        <<",\"orbit_size_histogram\":{";
    bool first=true;
    for(U i=1;i<=576;i++)if(sizes[i]){
        cerr<<(first?"":",")<<"\""<<i<<"\":"<<sizes[i];first=false;
    }
    cerr<<"}}\n";
    string output=argv[6];
    bool binary=output.size()>=4&&output.substr(output.size()-4)==".bin";
    ofstream out(output,ios::binary);
    if(!out)throw runtime_error("output");
    if(binary){
        for(size_t i=0;i<queries.size();i++){
            L key=get64(&qb[8*i]),count=cumulative[i];
            out.write((char*)&key,8);out.write((char*)&count,8);
        }
    }else{
    out<<"{\"depth\":"<<DEPTH<<",\"quotient_states\":"<<orbit_count
       <<",\"weighted_cumulative_words\":\""<<decimal(total)<<"\",\"queries\":[";
    for(size_t i=0;i<queries.size();i++)
        out<<(i?",":"")<<"{\"key\":"<<get64(&qb[8*i])
           <<",\"words_through_depth\":"<<cumulative[i]<<"}";
    out<<"],\"seconds\":"<<elapsed()<<"}\n";
    }
    if(!out)throw runtime_error("write");
    cerr<<"{\"stage\":\"complete\",\"weighted_cumulative_words\":\""<<decimal(total)
        <<"\",\"seconds\":"<<elapsed()<<"}\n";
}catch(const exception&e){cerr<<"error: "<<e.what()<<"\n";return 1;}
