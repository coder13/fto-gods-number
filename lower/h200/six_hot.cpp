#define main shared_unused_main
#include "six_shared.cpp"
#undef main
#include "six_hot.hpp"
#include <random>
using namespace sixhot;
using shared::graph;
void init(){
    threads=1;
    ifstream f("model",ios::binary);
    read(f,solved);read(f,D);read(f,moves);read(f,corners);
    for(int g=0;g<G;g++){read(f,pos[g]);read(f,col[g]);}
    for(U i=0;i<N;i++){read(f,edges[i]);read(f,orderH[i]);}
    read(f,control);buildMoves();shared::setup(f);
    check(f.peek()==EOF,"model tail");
}
template<size_t n> L slow(L x,const array<A,n>& path){
    for(auto a:path)x=shared::applyRow(x,a.g,a.m);
    return x;
}
template<size_t n> L fused(L x,const array<A,n>& path,const Plan& plan){
    return (L(pose(x,path))<<48)|plan.t(x);
}
template<size_t n> void trial(const vector<array<A,n>>& paths,const Bucket& source,
                              size_t stride,const Bucket& build){
    size_t count=stride*paths.size();
    Bucket base=build;
    vector<B> reference(count),actual(count);
    vector<L> full(count);
    auto input=[&](size_t i){return source[i%source.size()];};
    size_t i=0;
    for(auto path:paths){
        Plan plan;plan.build(path);
        for(size_t j=0;j<stride;j++,i++){
            auto x=input(i),y=slow(x,path);
            check(fused(x,path,plan)==y,"transform mismatch");
            full[i]=y;
            if(i%4096==0)base.push_back(y);
            if(i%4096==64||i%8192==0)base.push_back(shared::alternate(y));
        }
    }
    Keys table;
    table.clear(base.size());
    for(L v:base)table.insert(v);
    auto lookup=[&](L y){return B(table.has(y)+2*table.has(shared::alternate(y)));};
    for(i=0;i<count;i++)reference[i]=lookup(full[i]);
    Bucket ordered=base;
    sort(ordered.begin(),ordered.end());
    for(i=0;i<count;i++)if(i%4096==0||i%4096==64||i%781==0){
        auto has=[&](L x){return binary_search(ordered.begin(),ordered.end(),x);};
        check(reference[i]==has(full[i])+2*has(shared::alternate(full[i])),"sorted reference");
    }
    Filter filter;
    double start=seconds();
    filter.reset();
    for(L v:base)filter.add(v);
    double fill=seconds()-start;
    cout<<"depth "<<n<<" paths "<<paths.size()<<" rows "<<count<<" stride "<<stride
        <<" build "<<base.size()<<" filter_ms "<<fill*1e3<<" exact_nonempty "
        <<count_if(reference.begin(),reference.end(),[](B x){return x!=0;})<<endl;
    for(int mode:{0,1,2,2,1,0}){
        fill_n(actual.begin(),count,B(255));
        size_t k=0,passed=0;
        auto begin=seconds();
        for(const auto& path:paths){
            Plan plan;if(mode)plan.build(path);
            // Contiguous reads with the same source working set for every mode.
            const L* src=&source[k%source.size()];
            if(mode==0){
                for(size_t j=0;j<stride;j++)actual[k+j]=lookup(slow(src[j],path));
            }else if(mode==1){
                for(size_t j=0;j<stride;j++)actual[k+j]=lookup(fused(src[j],path,plan));
            }else{
                for(size_t j=0;j<stride;j++){
                    L z=plan.t(src[j]);
                    B hit=0;
                    if(filter.maybe(z)){
                        ++passed;
                        hit=lookup(z|(L(pose(src[j],path))<<48));
                    }
                    actual[k+j]=hit;
                }
            }
            k+=stride;
        }
        auto elapsed=seconds()-begin;
        check(actual==reference,"probe mismatch");
        cout<<"mode "<<mode<<" ns_per_row "<<elapsed*1e9/count<<" passed "<<passed<<endl;
    }
}
int main(){
    init();
    mt19937 rng(311232);
    auto randomRow=[&](){
        L v=rng()%C;
        int q[2][12],k[2]={};
        for(auto& a:q){for(int i=0;i<12;i++)a[i]=i%4;shuffle(a,a+12,rng);}
        for(int i=36;i<60;i++){int p=part(i);v=v*4+q[p][k[p]++];}
        return v;
    };
    Bucket source(4800*256),build(1250000);
    for(L& x:source)x=randomRow();
    for(L& x:build)x=randomRow();
    S e=26000;
    vector<array<A,2>> pairs;
    vector<array<A,3>> triples;
    while(!graph.ties[e].empty())++e;
    for(A a:graph.translatedIncoming[e])if(a.from<=e){
        for(A b:graph.incoming[a.from]){
            pairs.push_back({b,a});
            for(A c:graph.incoming[b.from])triples.push_back({c,b,a});
        }
    }
    check(!pairs.empty()&&!triples.empty(),"no paths");
    cout<<"edge "<<e<<endl;
    trial(pairs,source,76800,build);
    trial(triples,source,4800,build);
}
