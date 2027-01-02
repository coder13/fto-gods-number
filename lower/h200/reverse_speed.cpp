// ARM64 little-endian CPU prototype. Run from lower/h200:
// c++ -std=c++17 -O3 -march=native reverse_speed.cpp -o reverse_speed_test
// python3 -B -c 'import model,sys;sys.stdout.buffer.write(model.tables())' | ./reverse_speed_test
// Focus on the centre-hashing + A40 r11 lookup AFTER edge descriptor retrieval.
#define main worker_main
#include "engine.cu"
#undef main
#include <arm_neon.h>
#include <chrono>

struct alignas(16) Shuffle { uint8x16_t front,tail; uint8x16x2_t colors; };
Shuffle shuffle[G];
uint8x16x2_t centres(const Row& x){
    // 24 centres, with the middle eight bytes repeated, for indices 0..23.
    return {vld1q_u8(x.a+12),vextq_u8(vld1q_u8(x.a+20),vld1q_u8(x.a+20),8)};
}
void init(const Model& t){
    for(U k=0;k<G;++k){
        auto& a=t.g[k];
        B p[16],q[16]{};
        for(U j=0;j<24;++j){
            U z=a.pos.a[12+j]-12;
            check(z<24,"bad centre permutation");
            (j%6<4 ? p : q)[4*(j/6)+(j%6)%4]=z;
        }
        shuffle[k]={vld1q_u8(p),vld1q_u8(q),centres(a.col)};
    }
}
constexpr L Q=887503681;
L simd(U k,const Row& x){
    const Shuffle& s=shuffle[k];
    auto src=centres(x);
    auto permute=[&](uint8x16_t p){
        auto v=vqtbl2q_u8(src,p);
        return vqtbl2q_u8(s.colors,vsubq_u8(v,vdupq_n_u8(12)));
    };
    auto f=permute(s.front),t=permute(s.tail);
    auto lo=vreinterpretq_u8_u32(vdupq_n_u32(0x011f));
    auto hi=vreinterpretq_u8_u32(vdupq_n_u32(0x011f0000));
    auto a=vdotq_u32(vdupq_n_u32(0),f,lo);
    auto b=vdotq_u32(vmulq_n_u32(a,961),f,hi);
    auto c=vdotq_u32(vmulq_n_u32(b,961),t,lo);
    // Each lane is <=35*(31^6-1)/30. All merges wrap modulo 2^64.
    return (L(c[0])*Q+c[1])*(Q*Q)+(L(c[2])*Q+c[3]);
}
L scalar(const Sym& s,const Row& x){
    U h[4]{};
    for(U i=0;i<6;++i)for(U j=0;j<4;++j)
        h[j]=31*h[j]+image(s,x.a,12+6*j+i);
    return (L(h[0])*Q+h[1])*(Q*Q)+(L(h[2])*Q+h[3]);
}
// Freeze descriptors outside the timed region, including ALL tied actions.
struct Entry{Row row; U rep,first,end;};
std::vector<uint16_t> actions;
template<bool vectorized>
L hashRow(const Model& t,const Entry& e){
    L best=~L(0);
    for(U i=e.first;i<e.end;++i){
        U k=actions[i];
        best=std::min(best,mix(vectorized?simd(k,e.row):scalar(t.g[k],e.row)));
    }
    return mix(best^(L(e.rep)*0x9e3779b97f4a7c15ULL));
}
// Same four 64-bit probes and high product as midrange.patch.
constexpr L blocks=32771;
U bits[8*blocks];
template<L size> U* address(U* base,L h){
    return base+8*L((__uint128_t(h)*size)>>64);
}
template<bool write,L size=blocks> bool probe(L h,U* base=bits){
    U* p=address<size>(base,h);
    L a=mix(h+1);
    U miss=0;
    for(U i=0;i<4;++i){
        U bit=(a>>(6*i))&63,mask=1u<<(bit&31);
        U& w=p[2*i+(bit>>5)];
        if(write)w|=mask;
        else miss|=(w&mask)^mask;
    }
    return !miss;
}
void full(const Model& t);
int main(int argc,char** argv){
    Model t{};
    check(bool(std::cin.read(reinterpret_cast<char*>(&t),sizeof t)),"model");
    init(t);
    if(argc==2 && std::string(argv[1])=="full"){full(t);return 0;}
    check(argc==1,"expected no arguments or full");
    std::vector<Entry> rows;
    Node n{};
    U ties=0;
    for(U i=0;i<32768;++i){
        n=Node{t.frame[i%12],{}};
        L seed=i;
        for(U d=0;d<12;++d){
            U m;
            do {seed=mix(seed+1);m=seed&15;} while(d&&!t.allow[16*last(n,d)+m]);
            n=child(t,n,d,m);
        }
        Entry e{n.s,~0u,U(actions.size()),0};
        for(U k=0;k<G;++k){
            B edge[12];
            for(U j=0;j<12;++j)edge[j]=image(t.g[k],n.s.a,j);
            U r=rankEdge(edge);
            if(r<e.rep){actions.resize(e.first);e.rep=r;}
            if(r==e.rep)actions.push_back(k);
            if(i<1024){
                L h=0;
                for(U j=12;j<36;++j)h=31*h+image(t.g[k],n.s.a,j);
                check(h==simd(k,n.s) && h==scalar(t.g[k],n.s),"polynomial mismatch");
            }
        }
        e.end=U(actions.size());
        ties+=e.end-e.first>1;
        auto h=key(t,Map{},n.s);
        check(h==hashRow<true>(t,e) && h==hashRow<false>(t,e),"hash mismatch");
        if(i%16==0)probe<true>(h);
        rows.push_back(e);
    }
    check(ties && ties<rows.size(),"tie coverage");
    for(U i=0;i<47610310392ULL*blocks/(35840ULL*32768);++i)probe<true>(mix(i));
    U expected=0;
    for(U i=0;i<rows.size();++i){
        bool hit=probe<false>(hashRow<false>(t,rows[i]));
        if(i%16==0)check(hit,"false negative");
        expected+=hit;
    }
    std::cout<<rows.size()<<" keys, "<<ties<<" tied, "<<expected<<" admitted\n";
    auto bench=[&](auto fn){
        const U passes=48;
        U sum=0;
        auto start=std::chrono::steady_clock::now();
        for(U j=0;j<passes;++j)for(auto& e:rows)sum+=probe<false>(fn(t,e));
        auto stop=std::chrono::steady_clock::now();
        check(sum==passes*expected,"probe mismatch");
        return std::chrono::duration<double,std::nano>(stop-start).count()/(passes*rows.size());
    };
    for(U j=0;j<6;++j){
        double s,v;
        if(j%2){v=bench(hashRow<true>);s=bench(hashRow<false>);}
        else{s=bench(hashRow<false>);v=bench(hashRow<true>);}
        std::cout<<"scalar "<<s<<" NEON "<<v<<" ns/row\n";
    }
}

// Full first filtered layer. Preserve the exact production fallback on ties.
constexpr L largeBlocks=1ULL<<22; // 128 MiB
template<bool neon> L fast(const Model& t,Map m,const Row& x,U rank){
    U i=m.edge[rank];
    auto o=m.orbit[i>>10];
    if(o.count!=1)return key(t,m,x);
    U k=i&1023;
    return mix(mix(neon?simd(k,x):scalar(t.g[k],x))^(L(o.rep)*0x9e3779b97f4a7c15ULL));
}
struct Output{
    std::vector<Node> kept,hits;
    void clear(){kept.clear();hits.clear();}
    bool operator==(const Output& rhs) const{
        auto eq=[](auto& a,auto& b){
            return a.size()==b.size() && (a.empty()||!memcmp(a.data(),b.data(),a.size()*sizeof(Node)));
        };
        return eq(kept,rhs.kept)&&eq(hits,rhs.hits);
    }
};
template<int style>
void layer(const Model& t,Map map,U* filter,const std::vector<Node>& parents,Output& out){
    constexpr U width=64;
    Node buf[width];
    U ranks[width],n=0;
    L hashes[width];
    auto flush=[&](){
        for(U i=0;i<n;++i){
            hashes[i]=fast<(style==3)>(t,map,buf[i].s,ranks[i]);
            __builtin_prefetch(address<largeBlocks>(filter,hashes[i]),0,0);
        }
        for(U i=0;i<n;++i)
            if(probe<false,largeBlocks>(hashes[i],filter))out.kept.push_back(buf[i]);
        n=0;
    };
    for(const auto& p:parents)for(U m=0;m<16;++m){
        if(!t.allow[16*last(p,11)+m])continue;
        auto x=child(t,p,11,m);
        if(goal(t,x.s)>=0)out.hits.push_back(x);
        U r=rankEdge(x.s.a);
        if constexpr(style>=2){
            __builtin_prefetch(map.edge+r,0,0);
            buf[n]=x;
            ranks[n++]=r;
            if(n==width)flush();
        }else{
            auto h=fast<(style==1)>(t,map,x.s,r);
            if(probe<false,largeBlocks>(h,filter))out.kept.push_back(x);
        }
    }
    if constexpr(style>=2)flush();
}
void full(const Model& t){
    Index index;
    index.build(t);
    Map map{index.edge.data(),index.orbit.data(),index.stab.data()};
    std::vector<U> filter(largeBlocks*8);
    constexpr U inserts=47610310392ULL*largeBlocks/(35840ULL*32768);
    for(U i=0;i<inserts;++i)probe<true,largeBlocks>(mix(i),filter.data());
    std::vector<Node> parents(1u<<17);
    U count=0,ties=0;
    Output ref,result;
    for(U i=0;i<parents.size();++i){
        auto& p=parents[i];
        p=Node{t.frame[i%12],{}};
        L seed=i;
        for(U d=0;d<11;++d){
            U m;
            do {seed=mix(seed+1);m=seed&15;} while(d&&!t.allow[16*last(p,d)+m]);
            p=child(t,p,d,m);
        }
        for(U m=0;m<16;++m)if(t.allow[16*last(p,11)+m]){
            auto x=child(t,p,11,m);
            U r=rankEdge(x.s.a);
            auto h=key(t,map,x.s);
            check(fast<false>(t,map,x.s,r)==h&&fast<true>(t,map,x.s,r)==h,"full key mismatch");
            if(map.orbit[map.edge[r]>>10].count>1)++ties;
            if(goal(t,x.s)>=0)ref.hits.push_back(x);
            if(probe<false,largeBlocks>(h,filter.data()))ref.kept.push_back(x);
            ++count;
        }
    }
    std::cout<<"edge entries "<<index.edge.size()<<" filter bytes "<<filter.size()*sizeof(U)
             <<" synthetic inserts "<<inserts<<" parents "<<parents.size()<<" legal children "<<count
             <<" ties "<<ties<<" kept "<<ref.kept.size()<<" goals "<<ref.hits.size()<<"\n";
    using Clock=std::chrono::steady_clock;
    auto run=[&](auto fn){
        result.clear();
        auto begin=Clock::now();
        fn(t,map,filter.data(),parents,result);
        auto end=Clock::now();
        check(result==ref,"full output mismatch");
        return std::chrono::duration<double,std::nano>(end-begin).count()/count;
    };
    const auto variants=std::array{layer<0>,layer<1>,layer<2>,layer<3>};
    for(auto fn:variants)run(fn);
    std::cout<<"ns/legal child: scalar NEON tiled-scalar tiled-NEON\n";
    for(U j=0;j<8;++j){
        double tms[4];
        for(U k=0;k<4;++k){
            U idx=(j+(j<4?k:3-k))%4;
            tms[idx]=run(variants[idx]);
        }
        for(auto ms:tms)std::cout<<ms<<" ";
        std::cout<<std::endl;
    }
    std::cout<<"All direct keys and ordered outputs matched.\n";
}
