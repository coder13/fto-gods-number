// Compile with either nvcc or a plain C++17 compiler. See README.md.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <vector>
#ifdef __CUDACC__
#include <cuda_runtime.h>
#define HD __host__ __device__
#define GPU(call) do { auto rc = (call); if (rc != cudaSuccess) throw std::runtime_error(cudaGetErrorString(rc)); } while(0)
#else
#define HD
#endif
using B = uint8_t;
using U = uint32_t;
using L = uint64_t;
constexpr U G = 576, EDGES = 239500800, MAX_D = 24, MAX_R = 11;
void check(bool b, const char* msg) {
    if (!b) throw std::runtime_error(msg);
}
struct Row { B a[36]; };
struct Sym { Row pos, col; };
struct Model {
    B allow[256];
    Row move[16], frame[12];
    Sym g[G];
    uint16_t inv[G];
};
static_assert(sizeof(Model) == 43888);
struct Node {
    Row s;
    B path[12]; // low nibble first
};
HD U last(const Node& n, U depth) {
    return (n.path[(depth-1)/2] >> (((depth-1)&1)*4)) & 15;
}
HD Node child(const Model& t, const Node& n, U depth, U m) {
    Node y;
    for (U i=0; i<36; ++i) y.s.a[i] = n.s.a[t.move[m].a[i]];
    for (U i=0; i<12; ++i) y.path[i] = n.path[i];
    y.path[depth/2] |= B(m << ((depth & 1)*4));
    return y;
}
HD int goal(const Model& t, const Row& x) {
    // The label at the first edge determines the only possible frame.
    U f = 0;
    while (f<12 && t.frame[f].a[0]!=x.a[0]) ++f;
    if (f==12) return -1;
    for (U i=1; i<36; ++i) if (t.frame[f].a[i]!=x.a[i]) return -1;
    return int(f);
}
HD U rankEdge(const B* a) {
    U index = 0, seen = 0;
    for (U i=0; i<10; ++i) {
        U bit = 1u << a[i];
#ifdef __CUDA_ARCH__
        U less = __popc(seen & (bit-1));
#else
        U less = __builtin_popcount(seen & (bit-1));
#endif
        index = index*(12-i) + (a[i]-less);
        seen |= bit;
    }
    return index; // last two entries forced by parity
}
HD U image(const Sym& g, const B* x, U i) { return g.col.a[x[g.pos.a[i]]]; }
struct Orbit { U first, count, rep; };
struct Map {
    const U* edge;
    const Orbit* orbit;
    const uint16_t* stab;
};
// For each edge row, store one transporter to its smallest image. On ties,
// all transporters are obtained by composing with that image's stabilizer.
struct Index {
    std::vector<U> edge;
    std::vector<Orbit> orbit;
    std::vector<uint16_t> stab;
    void build(const Model& t) {
        edge.assign(EDGES, ~0u);
        std::array<B,12> x;
        std::iota(x.begin(), x.end(), 0);
        U id=0;
        do {
            if (x[10]>x[11]) continue;
            U r=id++;
            if (edge[r]!=~0u) continue;
            U parity=0;
            for (U i=0; i<12; ++i) for (U j=0; j<i; ++j) parity^=x[i]<x[j];
            if (parity) std::swap(x[10],x[11]);
            U begin=U(stab.size()), orbitId=U(orbit.size()), size=0;
            check(orbitId<(1u<<22) && rankEdge(x.data())==r, "orbit index");
            for (U k=0; k<G; ++k) {
                B y[12];
                for (U j=0; j<12; ++j) y[j]=B(image(t.g[k],x.data(),j));
                U s=rankEdge(y);
                if (s==r) stab.push_back(uint16_t(k));
                if (edge[s]==~0u) ++size;
                else check((edge[s]>>10)==orbitId, "edge orbit overlap");
                edge[s]=(orbitId<<10)|t.inv[k];
            }
            U count=U(stab.size())-begin;
            check(count*size==G, "orbit stabilizer");
            orbit.push_back({begin,count,r});
            if (parity) std::swap(x[10],x[11]);
        } while (std::next_permutation(x.begin(),x.end()));
        check(id==EDGES && std::find(edge.begin(),edge.end(),~0u)==edge.end(), "edge census");
        std::cerr<<"edge orbits "<<orbit.size()<<" stabilizers "<<stab.size()<<'\n';
    }
};
HD L mix(L x) {
    x ^= x>>30; x *= 0xbf58476d1ce4e5b9ULL;
    x ^= x>>27; x *= 0x94d049bb133111ebULL;
    return x^(x>>31);
}
// The minimum hash on the tied centre rows is invariant. Any collision
// merely admits additional paths, including collisions in the Bloom filter.
HD L key(const Model& t, const Map& map, const Row& x) {
    U rep=~0u;
    L best=~L(0);
    if (map.edge) {
        U i=map.edge[rankEdge(x.a)];
        const Sym& a=t.g[i&1023];
        Orbit o=map.orbit[i>>10];
        rep=o.rep;
        for (U j=0; j<o.count; ++j) {
            const Sym& b=t.g[map.stab[o.first+j]];
            L h=0;
            for (U z=12; z<36; ++z)
                h=31*h + b.col.a[image(a,x.a,b.pos.a[z])];
            L v=mix(h);
            if (v<best) best=v;
        }
    } else {
        for (U k=0; k<G; ++k) {
            const Sym& a=t.g[k];
            B e[12];
            for (U j=0; j<12; ++j) e[j]=B(image(a,x.a,j));
            U r=rankEdge(e);
            if (r>rep) continue;
            if (r<rep) { best=~L(0); rep=r; }
            L h=0;
            for (U j=12; j<36; ++j) h=31*h+image(a,x.a,j);
            L v=mix(h);
            if (v<best) best=v;
        }
    }
    return mix(best ^ (L(rep)*0x9e3779b97f4a7c15ULL));
}
struct Filter { U* words; L blocks; };
struct Tables {
    const Model* t;
    Map map;
    Filter f[MAX_R+1];
};
// 256-bit aligned block. Two bits in each lane. Writers and readers run
// in disjoint phases. No lossy eviction, bounded collision rate not assumed.
HD bool bloom(Filter f, L hash, bool write) {
    U* p=f.words+8*(hash%f.blocks);
    L a=mix(hash+1), b=mix(hash+2);
    U miss=0;
    for (U i=0; i<8; ++i) {
        U mask=(1u<<((a>>(5*i))&31))|(1u<<((b>>(5*i))&31));
        if (write) {
#ifdef __CUDA_ARCH__
            atomicOr(p+i,mask);
#else
            p[i]|=mask;
#endif
        } else miss|=(p[i]&mask)^mask;
    }
    return miss==0;
}
struct Counters { U kept, hits; };
HD U reserve(U* p) {
#ifdef __CUDA_ARCH__
    return atomicAdd(p,1u);
#else
    return (*p)++;
#endif
}
HD void expand(const Tables& t, const Node& parent, U m, U d, U limit, U radius,
               bool reverse, Counters* count, Node* next, Node* hits) {
    if (d && !(reverse && d==1) && !t.t->allow[16*last(parent,d)+m]) return;
    Node n=child(*t.t,parent,d,m);
    U r=limit-d-1;
    if (reverse) {
        L h=key(*t.t,t.map,n.s);
        for (U k=d+1; k<=radius; ++k) bloom(t.f[k],h,true);
    } else {
        if (goal(*t.t,n.s)>=0) hits[reserve(&count->hits)]=n;
        if (r && r<=radius && !bloom(t.f[r],key(*t.t,t.map,n.s),false)) return;
    }
    if (r) next[reserve(&count->kept)]=n;
}
#ifdef __CUDACC__
__global__ void kernel(Tables t, const Node* in, U size, U d, U limit, U radius,
                       bool reverse, Counters* count, Node* next, Node* hits) {
    U i=blockIdx.x*blockDim.x+threadIdx.x;
    if (i<16*size) expand(t,in[i/16],i%16,d,limit,radius,reverse,count,next,hits);
}
template<class T> T* allocate(L n, const T* src=nullptr) {
    T* p=nullptr;
    GPU(cudaMalloc(&p,n*sizeof(T)));
    if (src) GPU(cudaMemcpy(p,src,n*sizeof(T),cudaMemcpyHostToDevice));
    return p;
}
#else
template<class T> T* allocate(L n, const T* src=nullptr) {
    T* p=new T[n];
    if (src) std::copy_n(src,n,p);
    return p;
}
#endif
struct Search {
    Model model;
    Tables tables{};
    U depth, radius, split, shards, batch, firstMask;
    Node *buf[MAX_D+1]{}, *hits=nullptr;
    Counters* deviceCount=nullptr;
    std::vector<Node> prefixes, shortHits[MAX_D+1], hostHits;
    L seen[MAX_D+1]{}, found=0;
    Index index;
    void setup(bool fast) {
        for (U i=0; i<12; ++i) check(goal(model,model.frame[i])==int(i),"frame lookup");
        if (fast) {
            index.build(model);
            Map host{index.edge.data(),index.orbit.data(),index.stab.data()};
            Node x{model.frame[0],{}};
            U rnd=333;
            for (U i=0; i<10000; ++i) {
                check(key(model,host,x.s)==key(model,Map{},x.s),"edge index differential");
                rnd=rnd*1664525u+1013904223u;
                x=child(model,x,0,rnd>>28);
            }
            tables.map={allocate<U>(index.edge.size(),host.edge),
                        allocate<Orbit>(index.orbit.size(),host.orbit),
                        allocate<uint16_t>(index.stab.size(),host.stab)};
        }
        tables.t=allocate<Model>(1,&model);
        // MiB for each radius, total ~123 GiB at r=11.
        constexpr L mib[]={0,1,1,1,1,1,1,4,96,1536,12288,112640};
        for (U i=1; i<=radius; ++i) {
            L blocks=mib[i]*32768;
            U* p=allocate<U>(blocks*8);
#ifdef __CUDACC__
            GPU(cudaMemset(p,0,blocks*32));
#else
            std::fill_n(p,blocks*8,0u);
#endif
            tables.f[i]={p,blocks};
        }
        // Each input contributes at most sixteen records to either output.
        // Reuse buffers only after all descendants in that slice return.
        for (U i=0; i<=std::max(depth,radius); ++i)
            buf[i]=allocate<Node>(L(batch)*16);
        hits=allocate<Node>(L(batch)*16);
        deviceCount=allocate<Counters>(1);
    }
    void emit(const Node& n, U d) {
        int f=goal(model,n.s);
        check(f>=0,"device goal mismatch");
        std::cout<<"hit "<<f<<' ';
        if (!d) std::cout<<'-';
        for (U i=1; i<=d; ++i) std::cout<<"0123456789abcdef"[last(n,i)];
        std::cout<<'\n';
        ++found;
    }
    void visit(Node* in, U size, U d, bool reverse) {
        const U limit=reverse?radius:depth;
        check(size>0 && size<=batch && d<limit,"batch bounds");
        if (!reverse) {
            check(seen[d]<=~L(0)-size,"count overflow");
            seen[d]+=size;
        }
        Counters c{};
#ifdef __CUDACC__
        GPU(cudaMemset(deviceCount,0,sizeof(c)));
        kernel<<<(size*16+255)/256,256>>>(tables,in,size,d,limit,radius,reverse,deviceCount,buf[d+1],hits);
        GPU(cudaGetLastError());
        GPU(cudaMemcpy(&c,deviceCount,sizeof(c),cudaMemcpyDeviceToHost));
#else
        for (U i=0; i<size; ++i)
            for (U m=0; m<16; ++m)
                expand(tables,in[i],m,d,limit,radius,reverse,&c,buf[d+1],hits);
#endif
        check(c.kept<=16*size && c.hits<=16*size && (!reverse||!c.hits),"frontier overflow");
        if (c.hits) {
            const Node* h=hits;
#ifdef __CUDACC__
            hostHits.resize(c.hits);
            GPU(cudaMemcpy(hostHits.data(),hits,c.hits*sizeof(Node),cudaMemcpyDeviceToHost));
            h=hostHits.data();
#endif
            for (U i=0; i<c.hits; ++i) emit(h[i],d+1);
        }
        for (U pos=0; pos<c.kept; pos+=batch)
            visit(buf[d+1]+pos,std::min(batch,c.kept-pos),d+1,reverse);
    }
    void upload(U d, const Node* p, U n) {
#ifdef __CUDACC__
        GPU(cudaMemcpy(buf[d],p,sizeof(Node)*n,cudaMemcpyHostToDevice));
#else
        std::copy_n(p,n,buf[d]);
#endif
    }
    void buildFilters() {
        // Include length 0 and 1 in every filter, then all continuations
        // of first move 0. The second turn is deliberately unrestricted.
        if (!radius) return;
        Node root{model.frame[0],{}};
        Node one=child(model,root,0,0);
        Map map{index.edge.empty()?nullptr:index.edge.data(),index.orbit.data(),index.stab.data()};
        for (auto n : {root,one}) {
            L h=key(model,map,n.s);
            for (U r=1; r<=radius; ++r) {
                auto f=tables.f[r];
#ifdef __CUDACC__
                U block[8];
                U* p=f.words+8*(h%f.blocks);
                GPU(cudaMemcpy(block,p,sizeof(block),cudaMemcpyDeviceToHost));
                bloom({block,1},h,true);
                GPU(cudaMemcpy(p,block,sizeof(block),cudaMemcpyHostToDevice));
#else
                bloom(f,h,true);
#endif
            }
        }
        if (radius>1) { upload(1,&one,1); visit(buf[1],1,1,true); }
        std::cerr<<"suffix filters ready through "<<radius<<'\n';
    }
    void partition(const Node& n, U d) {
        if (d==split) { prefixes.push_back(n); return; }
        if (goal(model,n.s)>=0) shortHits[d].push_back(n);
        for (U m=0; m<16; ++m)
            if ((!d && (!firstMask || (firstMask & (1u<<m)))) ||
                (d && ((firstMask && d==1) || model.allow[16*last(n,d)+m])))
                partition(child(model,n,d,m),d+1);
    }
    void run(U shard) {
        check(shard<shards,"bad shard");
        std::fill_n(seen,MAX_D+1,0);
        found=0;
        U a=U(prefixes.size()*L(shard)/shards), b=U(prefixes.size()*L(shard+1)/shards);
        std::cout<<"begin "<<shard<<' '<<a<<' '<<b<<' '<<prefixes.size()<<std::endl;
        if (!shard)
            for (U d=0; d<split; ++d) for (const auto& n:shortHits[d]) emit(n,d);
        for (U i=a; i<b; i+=batch) {
            U size=std::min(batch,b-i);
            for (U j=i; j<i+size; ++j)
                if (goal(model,prefixes[j].s)>=0) emit(prefixes[j],split);
            if (depth>split) {
                upload(split,prefixes.data()+i,size);
                visit(buf[split],size,split,false);
            }
        }
        std::cout<<"done "<<shard<<' '<<found;
        for (U d=split; d<depth; ++d) std::cout<<' '<<seen[d];
        std::cout<<std::endl;
        check(bool(std::cout),"output failure");
    }
};
U arg(const char* s,U hi) {
    size_t end;
    L n=std::stoull(s,&end);
    check(n<=hi && end==std::strlen(s),"argument");
    return U(n);
}
int main(int argc,char** argv) try {
    check(argc==9 || argc==10,"expected model rootFile depth radius split shards batch fast [firstMask]");
    Search s{};
    auto load=[](const char* file,void* dst,size_t size) {
        std::ifstream f(file,std::ios::binary);
        check(f.read(static_cast<char*>(dst),size) && f.peek()==EOF,"input size");
    };
    load(argv[1],&s.model,sizeof(Model));
    Node root{};
    load(argv[2],&root.s,sizeof(Row));
    s.depth=arg(argv[3],MAX_D);
    s.radius=arg(argv[4],std::min(MAX_R,s.depth));
    s.split=arg(argv[5],std::min(6u,s.depth));
    s.shards=arg(argv[6],10000000);
    s.batch=arg(argv[7],1<<20);
    bool fast=arg(argv[8],1);
    s.firstMask=argc==10 ? arg(argv[9],65535) : 0;
    check(!s.firstMask || s.split>=2,"reduced first turn requires split>=2");
    check(s.shards && s.batch && (fast || s.radius<=6),"invalid size or large job without edge map");
    s.partition(root,0);
    check(s.shards<=s.prefixes.size(),"too many shards");
    s.setup(fast);
    s.buildFilters();
    U i;
    while (std::cin>>i) s.run(i);
    check(std::cin.eof(),"shard input");
    return 0;
} catch (const std::exception& e) {
    std::cerr<<"error: "<<e.what()<<'\n';
    return 1;
}
