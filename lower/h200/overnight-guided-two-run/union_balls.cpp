// Count the exact union of costed B-balls for all supplied common-edge seeds.
// The seed file holds (normalized-centres:48, corner-core:14, cost bucket:2).
#define FAMILY_WAVE_MANY_LIBRARY
#include "../family_wave_many.cpp"
#include "normalize_b.hpp"
#include <map>
#include <string>
#include <limits>
#include <sys/resource.h>

namespace exact {
using namespace many;
constexpr U CC=11520, TT=81, MM=8;
struct Mask {
    L lo=0,hi=0;
    void add(const Mask& b){lo|=b.lo;hi|=b.hi;}
    U extra(const Mask& b)const{
        return __builtin_popcountll(b.lo&~lo)+__builtin_popcountll(b.hi&~hi);
    }
};
using Layer=array<Mask,CC>;
vector<State> core,trit;
vector<array<S,MM>> ct;
vector<array<B,MM>> tt;
vector<U> parent,via,rankToCore,invCore;
vector<S> product;
array<Layer,4> masks;
array<U,4> sizes{};
vector<B> distance;
array<array<array<int,CC>,4>,4> pairCache;
const U face[MM]={3,4,6,7,11,12,14,15};
State unit;
string key(const State& p,U offset,U n){
    return string(reinterpret_cast<const char*>(p.data()+offset),n);
}
void setup(){
    iota(unit.begin(),unit.end(),0);
    bool fixed[60]{};
    for(U i=24;i<36;i++)fixed[i]=true;
    for(U f:{3U,4U,6U,7U})for(U i=36+3*f;i<39+3*f;i++)fixed[i]=true;
    unordered_map<string,U> ci,ti;
    core.push_back(unit);trit.push_back(unit);
    ci.emplace(key(unit,0,24),0);ti.emplace(key(unit,24,12),0);
    parent.push_back(0);via.push_back(0);
    vector<State> cg,tg;
    for(U m:face){
        State c=moves[m],t=moves[m];
        for(U j=0;j<60;j++)if(fixed[j])c[j]=j;else t[j]=j;
        cg.push_back(c);tg.push_back(t);
        check(mul(c,t)==moves[m]&&mul(t,c)==moves[m],"factor generators");
    }
    for(U i=0;i<core.size();i++){
        array<S,MM> row{};
        for(U j=0;j<MM;j++){
            State p=mul(core[i],cg[j]);auto [it,fresh]=ci.emplace(key(p,0,24),core.size());
            if(fresh){core.push_back(p);parent.push_back(i);via.push_back(j);}
            else check(core[it->second]==p,"core projection");
            check(it->second<CC,"core limit");row[j]=it->second;
        }
        ct.push_back(row);
    }
    for(U i=0;i<trit.size();i++){
        array<B,MM> row{};
        for(U j=0;j<MM;j++){
            State p=mul(trit[i],tg[j]);auto [it,fresh]=ti.emplace(key(p,24,12),trit.size());
            if(fresh)trit.push_back(p);else check(trit[it->second]==p,"trit projection");
            check(it->second<TT,"trit limit");row[j]=it->second;
        }
        tt.push_back(row);
    }
    check(core.size()==CC&&trit.size()==TT,"factor sizes");
    rankToCore.assign(CC,~U(0));invCore.resize(CC);
    for(U i=0;i<CC;i++){
        U rank=cornerId.at(cornerCode(mul(solved,core[i])));
        check(rankToCore[rank]==~U(0),"corner regular");rankToCore[rank]=i;
        invCore[i]=ci.at(key(many::inverse(core[i]),0,24));
    }
    product.resize(size_t(CC)*CC);
    for(U p=0;p<CC;p++){
        auto row=product.data()+size_t(p)*CC;row[0]=p;
        for(U q=1;q<CC;q++)row[q]=ct[row[parent[q]]][via[q]];
        check(row[invCore[p]]==0,"inverse core");
    }
    // Product table agrees with direct permutations on a deterministic panel.
    for(U i=0;i<1000;i++){
        U p=(i*7919+17)%CC,q=(i*3571+29)%CC;
        check(mul(core[p],core[q])==core[product[size_t(p)*CC+q]],"product table");
    }
    vector<B> dist(CC*TT,255);vector<U> queue;queue.reserve(CC*TT);
    dist[0]=0;queue.push_back(0);array<U,12> hist{};
    for(U i=0;i<queue.size();i++){
        U v=queue[i],c=v/TT,t=v%TT;B d=dist[v];check(d<12,"B depth");hist[d]++;
        for(U g=0;g<MM;g++){
            U w=U(ct[c][g])*TT+tt[t][g];
            if(dist[w]==255){dist[w]=d+1;queue.push_back(w);}
        }
    }
    const array<U,12> expected={1,8,48,288,1728,9896,51808,220111,480467,166276,2457,32};
    check(hist==expected&&queue.size()==CC*TT,"B histogram");
    distance=dist;
    for(U c=0;c<CC;c++)for(U t=0;t<TT;t++)for(U b=0;b<4;b++){
        if(dist[c*TT+t]>10-b)continue;
        Mask& m=masks[b][c];
        if(t<64)m.lo|=L(1)<<t;else m.hi|=L(1)<<(t-64);
        sizes[b]++;
    }
    check(sizes[3]==283888&&sizes[2]==764355&&sizes[1]==930631&&sizes[0]==933088,"ball sizes");
    for(auto& a:pairCache)for(auto& b:a)b.fill(-1);
}
U pairUnion(U b0,U b1,U rel){
    int& cached=pairCache[b0][b1][rel];if(cached>=0)return cached;
    U n=sizes[b0];
    const Mask* src=masks[b1].data();const Mask* base=masks[b0].data();
    auto row=product.data()+size_t(rel)*CC;
    for(U q=0;q<CC;q++)if(src[q].lo||src[q].hi)n+=base[row[q]].extra(src[q]);
    cached=n;return n;
}
U unionGroup(const vector<pair<U,U>>& seeds){
    check(!seeds.empty(),"empty group");
    // Smaller bucket gives the larger ball and is used as the origin.
    auto first=min_element(seeds.begin(),seeds.end(),[](auto a,auto b){return a.second<b.second;});
    U b0=first->second,p0=first->first,ip=invCore[p0];
    if(seeds.size()==1)return sizes[b0];
    if(seeds.size()==2){
        auto other=seeds[0].first==p0?seeds[1]:seeds[0];
        U rel=product[size_t(ip)*CC+other.first];
        return pairUnion(b0,other.second,rel);
    }
    Layer seen=masks[b0];U n=sizes[b0];
    for(auto [p,b]:seeds){
        if(p==p0)continue;
        U rel=product[size_t(ip)*CC+p];
        auto row=product.data()+size_t(rel)*CC;
        for(U q=0;q<CC;q++){
            const Mask& m=masks[b][q];if(!m.lo&&!m.hi)continue;
            Mask& dest=seen[row[q]];n+=dest.extra(m);dest.add(m);
        }
    }
    check(n<=CC*TT,"group bound");return n;
}
U bruteGroup(const vector<pair<U,U>>& seeds){
    vector<B> seen(CC*TT,0);U count=0;
    for(auto [p,b]:seeds){
        for(U q=0;q<CC;q++)for(U t=0;t<TT;t++){
            if(distance[q*TT+t]>10-b)continue;
            U v=U(product[size_t(p)*CC+q])*TT+t;
            if(!seen[v]){seen[v]=1;count++;}
        }
    }
    return count;
}

}

#ifndef EXACT_LIBRARY
int main(int argc,char** argv)try{
    using namespace exact;
    check(argc==5,"model edge seed-file binary|radius7-samples|priced-samples");
    threads=2;init(argv[1],argv[3],0);
    U edge=stoul(argv[2]);check(edge<N&&orderH[edge]==1,"free edge");
    bnorm::setupNorm(edge);
    check(bnorm::canonical_edges==81&&bnorm::multiplier==283888,
          "edge classes must be free and distinct");
    exact::setup();
    double prepared=seconds();
    vector<L> seeds;string mode=argv[4];
    if(mode=="binary"){
        ifstream f(argv[3],ios::binary|ios::ate);check(bool(f),"seed file");
        auto bytes=f.tellg();check(bytes>0&&bytes%8==0,"seed size");
        seeds.resize(size_t(bytes)/8);f.seekg(0);f.read(reinterpret_cast<char*>(seeds.data()),bytes);
        check(bool(f),"seed read");
    }else{
        check(mode=="radius7-samples"||mode=="priced-samples","mode");
        ifstream f(argv[3]);U id,len,cat;string h;
        while(f>>id>>len>>cat>>h){
            check(len<=16&&h.size()==120,"sample");
            State x;for(U j=0;j<60;j++)x[j]=stoul(h.substr(2*j,2),nullptr,16);
            check(edgeOf(x)==edge,"sample edge");
            L row=pack(x),norm=bnorm::normalized(row);
            U b=mode=="radius7-samples"?3:(len>13?len-13:0);
            seeds.push_back((norm<<16)|((row>>48)<<2)|b);
        }
        check(f.eof(),"sample parse");
    }
    L raw=seeds.size();sort(seeds.begin(),seeds.end());
    seeds.erase(unique(seeds.begin(),seeds.end(),[](L a,L b){return (a>>2)==(b>>2);}),seeds.end());
    L distinct=seeds.size(),groups=0,total=0,onePer=0;
    U bruteMulti=0,bruteSingle=0;
    map<U,L> multiplicity;array<L,4> buckets{};
    for(size_t i=0;i<seeds.size();){
        size_t j=i;L norm=seeds[i]>>16;
        vector<pair<U,U>> group;
        while(j<seeds.size()&&(seeds[j]>>16)==norm){
            U rank=(seeds[j]>>2)&16383,b=seeds[j]&3;
            check(rank<CC,"corner rank");group.emplace_back(rankToCore[rank],b);buckets[b]++;j++;
        }
        U best=3;for(auto [p,b]:group)best=min(best,b);
        U n=unionGroup(group);
        if((group.size()>1&&bruteMulti<32)||(group.size()==1&&bruteSingle<2)){
            check(n==bruteGroup(group),"brute group control");
            auto reversed=group;reverse(reversed.begin(),reversed.end());
            check(n==unionGroup(reversed),"order control");
            if(group.size()>1)bruteMulti++;else bruteSingle++;
        }
        total+=n;onePer+=sizes[best];groups++;multiplicity[group.size()]++;
        i=j;
    }
    check(total>=onePer&&total<=groups*L(CC)*TT,"total bounds");
    cout<<"{\"raw_tokens\":"<<raw<<",\"distinct_priced_seeds\":"<<distinct
        <<",\"b_orbits\":"<<groups<<",\"one_seed_per_orbit\":"<<onePer
        <<",\"exact_scoped_classes\":"<<total<<",\"additional_from_overlap\":"<<total-onePer
        <<",\"ball_sizes\":["<<sizes[0]<<","<<sizes[1]<<","<<sizes[2]<<","<<sizes[3]<<"]"
        <<",\"multiplicity\":{";
    bool comma=false;for(auto [m,n]:multiplicity){if(comma)cout<<",";comma=true;cout<<"\""<<m<<"\":"<<n;}
    cout<<"},\"seed_buckets\":["<<buckets[0]<<","<<buckets[1]<<","<<buckets[2]<<","<<buckets[3]<<"]"
        <<",\"brute_multi_controls\":"<<bruteMulti<<",\"brute_single_controls\":"<<bruteSingle
        <<",\"setup_seconds\":"<<prepared<<",\"total_seconds\":"<<seconds()<<"}"<<endl;
    rusage r{};getrusage(RUSAGE_SELF,&r);
    cerr<<"maxrss_native "<<r.ru_maxrss<<" inblock "<<r.ru_inblock<<" outblock "<<r.ru_oublock<<"\n";
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}

#endif // EXACT_LIBRARY
