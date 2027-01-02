// One physical lift per solved-colored shell representative. Positive only.
#define PACKED_LIBRARY
#include "twist_packed.cpp"
#include <unordered_set>
#include "six_mixed_cycle.hpp"
using Sites=array<B,24>;
using Path=array<Link,3>;
State rot[12],A[G];
B renameMove[G][17],frameMap[G][12];
struct Lift{L row,word;Sites site;};
using Front=vector<vector<Lift>>;
struct Target{State t;array<S,C> pose;};
State mul(const State& a,const State& b){
    State x;for(int i=0;i<60;i++)x[i]=a[b[i]];return x;
}
State permutation(L w,int d){
    check((w>>(4*d))<12,"bad frame");
    State x=rot[w>>(4*d)];
    while(d--)x=mul(x,moves[(w>>(4*d))&15]);
    return x;
}
void setup(){
    for(int g=0;g<G;g++){
        check(mul(solved,A[g])==mul(col[g],solved),"invalid A");
        for(int k=0;k<12;k++){
            auto r=mul(A[g],mul(rot[k],pos[g]));
            frameMap[g][k]=find(rot,rot+12,r)-rot;
            check(frameMap[g][k]<12,"frame conjugation");
        }
        for(int m=0;m<=16;m++){
            int j=0;
            for(;j<=16;j++)if(mul(moves[m],pos[g])==mul(pos[g],moves[j]))break;
            check(j<=16,"move conjugation");
            renameMove[g][m]=j;
        }
    }
}
L append(L w,int d,Link a){
    L z=frameMap[a.g][w>>(4*d)];
    while(d--)z=(z<<4)|renameMove[a.g][(w>>(4*d))&15];
    return a.m==16?z:(z<<4)|renameMove[a.g][a.m];
}
Sites lift(const Sites& v,Link a){
    Sites z;
    for(int j=0;j<24;j++)z[j]=A[a.g][36+v[moves[a.m][pos[a.g][j+36]]-36]]-36;
    return z;
}
L applyRow(L v,Link a){
    return L(symCorner[a.g][moveCorner[a.m][v>>48]])<<48|centre[a.m][a.g](v);
}
void verify(const Lift& x,int d,U e){
    State v=permutation(x.word,d),y=mul(solved,v);
    check(edgeOf(y)==e&&pack(y)==x.row,"colored replay");
    for(int j=0;j<24;j++)check(x.site[j]+36==v[j+36],"site replay");
}
Front shell(int depth){
    Front prev(N),now(N);
    Lift root{pack(solved),0,{}};
    iota(root.site.begin(),root.site.end(),0);
    now[edgeOf(solved)].push_back(root);
    constexpr U expected[]={1,1,6,56,726,9341,120275,1545862,19851275};
    check(depth>=1&&depth<=8,"unsupported depth");
    for(int d=0;d<depth;d++){
        Front next(N);
        U count=0,nties=0;
        for(U e=0;e<N;e++){
            size_t n=0;
            for(auto a:incoming[e])n+=now[a.from].size();
            if(!n)continue;
            next[e].reserve(n);
            Keys keys;keys.clear(n+now[e].size()+prev[e].size());
            for(auto& x:prev[e])keys.insert(x.row);
            for(auto& x:now[e])keys.insert(x.row);
            for(auto a:incoming[e])for(auto& x:now[a.from]){
                L v=applyRow(x.row,a),best=v;
                S tie=0;
                for(S g:ties[e]){
                    L y=applyRow(v,{e,g,16});
                    if(y<best){tie=g;best=y;}
                }
                if(!keys.insert(best))continue;
                Lift child{best,append(x.word,d,a),lift(x.site,a)};
                if(tie){
                    Link b{e,tie,16};
                    child.word=append(child.word,d+1,b);
                    child.site=lift(child.site,b);
                    nties++;
                }
                verify(child,d+1,e);
                next[e].push_back(child);
                count++;
            }
        }
        check(count==expected[d+1],"shell count");
        cout<<"verified shell "<<d+1<<" rows "<<count<<" tie changes "<<nties<<endl;
        prev=std::move(now);now=std::move(next);
    }
    return now;
}
struct Plan {
    Sites left,src;
#if defined(__aarch64__)
    uint8x16x2_t lookup;
    uint8x16_t low;
    uint8x8_t high;
#endif
    void build(const Path& path,const State& target,S g){
        State a=moves[16],b=moves[16];
        for(auto x:path){
            a=mul(A[x.g],a);
            b=mul(b,mul(moves[x.m],pos[x.g]));
        }
        for(int j=0;j<24;j++){
            left[j]=digit[col[g][target[a[36+j]]]-36];
            src[j]=b[pos[g][59-j]]-36;
        }
#if defined(__aarch64__)
        lookup.val[0]=vld1q_u8(left.data());
        lookup.val[1]=vcombine_u8(vld1_u8(left.data()+16),vdup_n_u8(0));
        low=vld1q_u8(src.data());high=vld1_u8(src.data()+16);
#endif
    }
    L scalar(const Sites& x)const{
        L r=0;for(int j=0;j<24;j++)r|=L(left[x[src[j]]])<<(2*j);return r;
    }
    L fast(const Sites& x)const{
#if defined(__aarch64__)
        uint8x16x2_t q;
        q.val[0]=vld1q_u8(x.data());
        q.val[1]=vcombine_u8(vld1_u8(x.data()+16),vdup_n_u8(0));
        auto a=vqtbl2q_u8(lookup,vqtbl2q_u8(q,low));
        auto b=vqtbl2_u8(lookup,vqtbl2_u8(q,high));
        auto w=vreinterpretq_u8_u32(vdupq_n_u32(0x40100401));
        auto z=vpaddq_u8(vmulq_u8(a,w),vmulq_u8(vcombine_u8(b,vdup_n_u8(0)),w));
        return vget_lane_u64(vreinterpret_u64_u8(vpadd_u8(vget_low_u8(z),vget_high_u8(z))),0);
#else
        return scalar(x);
#endif
    }
};
template<size_t n> L pathword(const Lift& x,int d,const array<Link,n>& p){
    L w=x.word;for(auto a:p)w=append(w,d++,a);return w;
}
template<class F>void iterate(const Front& front,U e,F fn){
    for(auto a:incoming[e])for(auto b:incoming[a.from])for(auto c:incoming[b.from]){
        auto& source=front[c.from];
        if(!source.empty())fn(Path{c,b,a},source);
    }
}
void probe(const Front& front,int d,U e,const Target& t,int variant,ofstream& out){
    Edge x;for(int j=0;j<12;j++)x[j]=t.t[edges[e][j]];
    auto canon=canonical(x);S g=canon.second;
    U f=edgeId.at(edgeCode(canon.first));
    unordered_map<L,L> table;
    U built=0,matched=0,probes=0;
    iterate(front,e,[&](const Path& p,const vector<Lift>& rows){
        Plan plan;plan.build(p,t.t,g);
        for(const auto& x:rows){
            S k=x.row>>48;
            for(auto a:p)k=symCorner[a.g][moveCorner[a.m][k]];
            L y=(L(symCorner[g][t.pose[k]])<<48)|plan.fast(x.site);
            auto w=pathword(x,d,p);
            auto direct=mul(col[g],mul(t.t,mul(permutation(w,d+3),pos[g])));
            check(edgeOf(direct)==f&&pack(direct)==y,"left mixed replay");
            table.emplace(normalize(f,y),w);
            ++built;
        }
    });
    // Keep trivial destinations for one-step route export, checking all
    // sewn rows above even when the destination has a nontrivial tie.
    if(orderH[f]!=1)return;
    iterate(front,f,[&](const Path& p,const vector<Lift>& rows){
        for(const auto& x:rows){
            L y=x.row;
            for(auto a:p)y=applyRow(y,a);
            ++probes;
            auto it=table.find(y);if(it==table.end())continue;
            auto w=pathword(x,d,p);
            auto left=mul(col[g],mul(t.t,mul(permutation(it->second,d+3),pos[g])));
            check(mul(solved,permutation(w,d+3))==left,"wrong intersection");
            if(matched++==0)out<<variant<<" "<<g<<" "<<it->second<<" "<<w<<endl;
        }
    });
    cout<<"lift "<<variant<<" build "<<built<<" distinct "<<table.size()
        <<" probes "<<probes<<" hits "<<matched<<endl;
}
void cycles(const Front& front){
    using C3=six_mixed::Cycle;
    vector<C3::Perm> choices;
    C3::Perm p={0,1,2,3};
    do{
        bool ok=true;
        for(unsigned i=0;i<4;i++)if(p[p[p[i]]]!=i)ok=false;
        if(ok)choices.push_back(p);
    }while(next_permutation(p.begin(),p.end()));
    check(choices.size()==9,"cycle count");
    vector<L> xs;
    for(auto& v:front)for(auto& x:v)xs.push_back(x.row);
    L total=0;
    for(auto& a:choices)for(auto& b:choices){
        if(a==choices[0]&&b==choices[0])continue;
        C3 t(a,b);
        for(auto x:xs){
            L y=x&MASK,v=t.key(x);
            for(int step=0;step<3;step++){
                auto w=t.key(y);
                check((v&MASK)==(w&MASK)&&C3::exponent(v,w)==unsigned(step),"tag mismatch");
                L z=0;
                for(int k=0;k<24;k++){
                    auto& q=part(59-k)?b:a;
                    z|=L(q[(y>>(2*k))&3])<<(2*k);
                }
                check(t.apply(y)==z,"cycle scalar mismatch");
                y=z;++total;
            }
            check(y==(x&MASK),"cycle roundtrip");
        }
    }
    double start=seconds();L sum=0;
    for(auto& a:choices)for(auto& b:choices){
        if(a==choices[0]&&b==choices[0])continue;
        C3 t(a,b);
        for(auto x:xs)sum+=t.key(x);
    }
    cout<<"cycle checks "<<total<<" ns/key "<<3e9*(seconds()-start)/total<<" checksum "<<sum<<endl;
}
void bench(const Front& front,const Target& t){
    vector<Sites> rows;
    for(auto& v:front)for(auto& x:v)rows.push_back(x.site);
    check(!rows.empty(),"benchmark input");
    vector<Plan> plans(256);
    for(int i=0;i<256;i++){
        Path p;
        for(int j=0;j<3;j++)p[j]={0,S((197*i+11*j)%G),B((i+3*j)%16)};
        plans[i].build(p,t.t,(11*i)%G);
        for(size_t k=0;k<rows.size();k+=257)
            check(plans[i].fast(rows[k])==plans[i].scalar(rows[k]),"NEON mismatch");
    }
    auto run=[&](bool fast){
        double start=seconds();L total=0;
        for(auto& p:plans){
            if(fast)for(auto& x:rows)total+=p.fast(x);
            else for(auto& x:rows)total+=p.scalar(x);
        }
        cout<<(fast?"NEON":"scalar")<<" ns/row "<<1e9*(seconds()-start)/rows.size()/plans.size()<<endl;
        return total;
    };
    auto sum=run(false);check(run(true)==sum&&run(true)==sum&&run(false)==sum,"benchmark checksum");
}
#ifndef SIX_MIXED_LIBRARY
int main(){
    threads=1;
    ifstream f("model",ios::binary);
    read(f,solved);read(f,D);read(f,moves);read(f,corners);
    for(int g=0;g<G;g++){read(f,pos[g]);read(f,col[g]);}
    for(U i=0;i<N;i++){read(f,edges[i]);read(f,orderH[i]);}
    read(f,control);read(f,rot);read(f,A);
    U e;read(f,e);Target targets[8];
    for(auto& t:targets){read(f,t.t);read(f,t.pose);}
    check(f.peek()==EOF&&e<N,"bad model");
    buildMoves();buildGraph();setup();
    auto front=shell(5);
    ofstream out("mixed-hits");
    for(int i=0;i<8;i++)probe(front,5,e,targets[i],i,out);
    bench(front,targets[0]);
    cycles(front);
}

#endif
