// Minimum number of A turns, with all B turns free. No search depth cutoff.
// The model and balanced row rank are shared with the two-end census.
#define GLOBAL_CHECKER_CELLS_LIBRARY
#include "global_checker_cells.cpp"
#include <fstream>

namespace demand {
using mass::product;
using mass::Table;
using mass::pack;
using cells::elapsed;
using cells::rank24;
using cells::code;
constexpr U N=369600;
constexpr B unseen=255;
const E start={0,0,0,1,1,1,2,2,2,3,3,3};
vector<U> bits(N);
struct Rel {
    E slots;
    array<B,4> name;
    E apply(E x) const {
        E y=product(x,slots);
        for(auto& v:y)v=name[v];
        return y;
    }
};
Rel relation(P left,P right){
    auto r=colors(prod(sol,left),Bset);
    Rel z{restrictTo(right,Bset),{}};
    for(U i=0;i<12;i++)z.name[i/3]=r[i];
    for(U i=0;i<12;i++)ck(z.name[i/3]==r[i],"split face");
    return z;
}
// The four colours are a two-bit alphabet. Scatter six input slots at
// a time into their output bitplanes. Name changes are part of scatter.
struct Scatter {
    U lo[4096]{},hi[4096]{};
    explicit Scatter(const Rel& r){
        E a=mass::inverse(r.slots);
        // Each two-bit extension quadruples the partial table.
        U n=1;
        for(U j=0;j<6;j++){
            for(int v=3;v>=0;v--){
                U z=r.name[v],m=(z&1)+((z>>1)<<12);
                U k=((v&1)+((v>>1)<<6))<<j;
                for(U t=0;t<n;t++){
                    U i=(t&((1U<<j)-1))|((t>>j)<<6);
                    lo[k+i]=lo[i]|(m<<a[j]);
                    hi[k+i]=hi[i]|(m<<a[j+6]);
                }
            }
            n*=4;
        }
    }
    inline U apply(U x)const{
        return rank24(lo[(x&63)|((x>>6)&4032)] | hi[((x>>6)&63)|((x>>12)&4032)]);
    }
};
struct EdgeID { U index; unsigned short left,right; };
struct Arc { U to; Rel transform; };
struct Block {
    E edge;
    vector<Rel> stabilizer;
    vector<Arc> next;
    U weight=0;
    vector<B> depth;
    vector<U> wave;
    vector<U> fresh;
};
vector<Block> blocks;
Table<EdgeID> ids;
E lab[36]; // Change the first encountered edge of each B face to its least label.
E canonical(E e){
    B assigned[36]{};
    for(B& x:e){
        if(!assigned[x]){
            auto& row=lab[x];
            for(int j=0;j<12;j++)if(row[j])assigned[j+24]=row[j];
        }
        x=assigned[x];
    }
    return e;
}
E change(P left,E e,P right){
    E y;
    for(U j=0;j<12;j++)y[j]=left[e[right[j+24]-24]];
    return y;
}
EdgeID locate(E e){
    e=canonical(e);
    auto key=pack(e);
    if(auto pos=ids.find(key);pos!=ids.end())return pos->second;
    U h=blocks.size();
    blocks.emplace_back();
    Block& group=blocks.back();
    group.edge=e;
    for(unsigned short i=0;i<12;i++)for(unsigned short j=0;j<rightSide.size();j++){
        E y=canonical(change(rot[i],e,rightSide[j]));
        auto hit=ids.emplace(pack(y),EdgeID{h,i,j});
        ck(hit.first->second.index==h,"edge overlap");
        if(hit.second)group.weight+=81;
        if(y==e)group.stabilizer.push_back(relation(rot[i],rightSide[j]));
    }
    ck(group.weight*group.stabilizer.size()==972*972,"edge weight");
    return ids.at(key);
}
void geometry(){
    for(U x=24;x<36;x++){
        B best=36;
        for(auto& t:H[1].trits)best=min(best,t[x]);
        for(U j=24;j<36;j++){
            set<B> z;
            for(auto& t:H[1].trits)if(t[x]==best)z.insert(t[j]);
            lab[x][j-24]=z.size()==1?*z.begin():0;
        }
        ck(count(lab[x].begin(),lab[x].end(),0)==9,"left reduction");
    }
    ids.reserve(2956800);
    locate(edge(id));
    for(U h=0;h<blocks.size();h++){
        const E e=blocks[h].edge;
        for(auto& b:H[1].trits)for(auto f:F[0])for(int j:{f+0,f+8}){
            auto t=prod(b,mv[j]);
            E y=change(id,e,t);
            EdgeID a=locate(y);
            auto l=inv(rot[a.left]),r=inv(rightSide[a.right]);
            ck(canonical(change(l,y,r))==blocks[a.index].edge,"wrong transport");
            blocks[h].next.push_back({a.index,relation(l,prod(t,r))});
        }
    }
    ck(ids.size()==2956800,"edge census");
    U sum=0;
    for(auto& g:blocks){
        sum+=g.weight;
        ck(g.next.size()==648,"branching");
        g.depth.assign(N,unseen);
    }
    ck(sum==239500800,"edge population");
    cout<<"edges "<<blocks.size()<<" "<<sum<<" "<<blocks.size()*N<<endl;
}
void initRows(){
    cells::prepareIndex();
    E y=start;
    do{
        U b=code(y);
        bits[rank24(b)]=b;
    }while(next_permutation(y.begin(),y.end()));
}
vector<B> palette(){
    // Independent exact graph of the corner-relative A colours.
    set<E> generators;
    for(int f:F[0])for(int j:{f,f+8}){
        P delta=prod(mv[j],inv(lift(mv[j])));
        set<E> next;
        for(auto& k:H[1].core){
            E p=restrictTo(prod(k,prod(delta,inv(k))),A);
            int n=0;
            for(int i=0;i<12;i++)n+=p[i]!=i;
            ck(n==3,"normalized cycle");
            next.insert(p);
        }
        if(generators.empty())generators=next;
        ck(generators==next&&next.size()==320,"generator mismatch");
    }
    vector<B> d(N,unseen);
    vector<E> q{start};
    d[rank24(code(start))]=0;
    for(U j=0;j<q.size()&&q.size()<N;j++){
        E x=q[j];
        B cost=d[rank24(code(x))]+1;
        for(auto& p:generators){
            E y=product(x,p);
            U i=rank24(code(y));
            if(d[i]==unseen){d[i]=cost;q.push_back(y);}
        }
    }
    ck(q.size()==N,"palette incomplete");
    return d;
}
E unpack(U x){
    E y;
    for(U j=0;j<12;j++)y[j]=((x>>j)&1)+2*((x>>(j+12))&1);
    return y;
}
void mark(Block& g,U i,B d){
    if(g.depth[i]==unseen){g.depth[i]=d;g.fresh.push_back(i);}
}
void saturate(Block& g,B d){
    if(g.stabilizer.size()==1)return;
    U size=g.fresh.size();
    for(U j=0;j<size;j++){
        auto x=unpack(bits[g.fresh[j]]);
        for(auto& r:g.stabilizer)mark(g,rank24(code(r.apply(x))),d);
    }
}
L probes=0;
void push(B d){
    for(auto& g:blocks)if(!g.wave.empty()){
        for(auto& a:g.next){
            auto& dest=blocks[a.to];
            probes+=g.wave.size();
            if(g.wave.size()<400){
                for(auto i:g.wave)
                    mark(dest,rank24(code(a.transform.apply(unpack(bits[i])))),d);
            }else{
                Scatter v(a.transform);
                for(auto i:g.wave)mark(dest,v.apply(bits[i]),d);
            }
        }
    }
    for(auto& g:blocks)saturate(g,d);
}
void pull(B d){
    vector<U> holes;
    holes.reserve(N);
    for(auto& g:blocks){
        holes.clear();
        for(U i=0;i<N;i++)if(g.depth[i]==unseen)holes.push_back(i);
        // Searching backwards tests membership in a saturated set.
        auto order=g.next;
        stable_sort(order.begin(),order.end(),[](const Arc& a,const Arc& b){
            return blocks[a.to].wave.size()>blocks[b.to].wave.size();
        });
        for(auto& a:order){
            if(holes.empty()||blocks[a.to].wave.empty())break;
            auto& dest=blocks[a.to];
            probes+=holes.size();
            if(holes.size()<400){
                U n=0;
                for(U i:holes){
                    U k=rank24(code(a.transform.apply(unpack(bits[i]))));
                    if(dest.depth[k]==d-1)mark(g,i,d);
                    else holes[n++]=i;
                }
                holes.resize(n);
            }else{
                Scatter v(a.transform);
                U n=0;
                for(U i:holes){
                    if(dest.depth[v.apply(bits[i])]==d-1)mark(g,i,d);
                    else holes[n++]=i;
                }
                holes.resize(n);
            }
        }
    }
}
void histogram(const char* name,const vector<B>& d){
    cout<<name;
    B hi=*max_element(d.begin(),d.end());
    ck(hi!=unseen,"unreached");
    for(int i=0;i<=hi;i++)cout<<" "<<count(d.begin(),d.end(),i);
    cout<<endl;
}
void census(){
    mark(blocks[0],rank24(code(start)),0);
    saturate(blocks[0],0);
    U remaining=N*blocks.size();
    for(int d=0;remaining;d++){
        U wave=0;
        L count=0;
        for(auto& g:blocks){
            swap(g.wave,g.fresh);
            g.fresh.clear();
            wave+=g.wave.size();
            count+=L(g.weight)*g.wave.size();
        }
        ck(wave&&wave<=remaining&&d<100,"BFS stalled");
        remaining-=wave;
        cout<<"layer "<<d<<" "<<wave<<" "<<count<<endl;
        cerr<<"depth "<<d<<" remaining "<<remaining<<" probes "<<probes<<" sec "<<elapsed()<<endl;
        if(!remaining)break;
        if(wave*L(24)<remaining)push(d+1);
        else pull(d+1);
    }
}
}
#ifndef DEMAND_LIBRARY
int main(int argc,char**argv)try{
    using namespace demand;
    elapsed();
    setup();
    initRows();
    auto p=palette();
    histogram("palette",p);
    geometry();
    census();
    if(argc==2){
        ofstream out(argv[1],ios::binary);
        ck(out.good(),"file");
        out.write((char*)p.data(),N);
        for(auto& g:blocks)out.write((char*)g.depth.data(),N);
        out.close();
        ck(out.good(),"write table");
    }
    return 0;
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
#endif
