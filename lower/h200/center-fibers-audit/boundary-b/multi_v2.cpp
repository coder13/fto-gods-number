// Shared-body three-target fork of single_target.cpp. See shared.py for replay.
// Keep the reference shell, graph and action definitions in one place.
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wreturn-type"
#define main unused_single_target_lifted_reference
#include "../../six_lifted_shell.cpp"
#undef main
#pragma GCC diagnostic pop
#include "../../six_incidence_counts.hpp"
#include <sstream>
#include <set>
#include <iomanip>
#include <cstring>
#ifdef __AVX2__
#include <immintrin.h>
#endif
namespace exact {
struct Inc { U src; S g; B v; };
vector<Inc> incidence[N];
State original;
vector<Target> variants;
array<array<S,C>,2> otherPose[48];
const array<S,C>& targetPose(U v,U k){return k?otherPose[v][k-1]:variants[v].pose;}
Front ball(N);
vector<L> builds(N),probes(N),leftCounts(N),sizes(N);
constexpr L wordmask=(L(1)<<60)-1;
constexpr L totals[]={1,1,6,56,726,9341,120276,1545965,19855181};
constexpr U normal[]={1,16,208,2688,34752};
U ltail,rtail,base;
bool reduce,compareAll;
void fillBall(){
    Front cur(N),prev(N);
    Lift root{pack(solved),0,{}};
    iota(root.site.begin(),root.site.end(),0);
    cur[edgeOf(solved)].push_back(root);
    for(U d=0;d<=base;d++){
        L count=0;
        for(U e=0;e<N;e++){
            count+=cur[e].size();
            for(auto x:cur[e]){
                x.word|=L(d)<<60;ball[e].push_back(x);
            }
            sizes[e]=ball[e].size();
        }
        check(count==totals[d],"lifted layer cardinality");
        cout<<"layer "<<d<<" "<<count<<" "<<seconds()<<endl;
        if(d==base)break;
        Front next(N);
        parallel(N,[&](U e){
            auto& tmp=next[e];
            size_t n=0;
            for(auto a:incoming[e])n+=cur[a.from].size();
            if(!n)return;
            tmp.reserve(n);
            for(auto a:incoming[e])for(auto& x:cur[a.from]){
                auto y=labeled::arc(x,d,a),best=y;
                for(S g:ties[e]){
                    auto z=labeled::arc(y,d+1,{e,g,16});
                    if(labeled::lessKey(z,best))best=z;
                }
                tmp.push_back(best);
            }
            sort(tmp.begin(),tmp.end(),labeled::lessKey);
            tmp.erase(unique(tmp.begin(),tmp.end(),labeled::equalKey),tmp.end());
            auto seen=[&](const Lift& x){
                for(auto layer:{&cur[e],&prev[e]})
                    if(binary_search(layer->begin(),layer->end(),x,labeled::lessKey))return true;
                return false;
            };
            tmp.erase(remove_if(tmp.begin(),tmp.end(),seen),tmp.end());
            for(auto& x:tmp)verify(x,d+1,e);
        });
        prev=std::move(cur);cur=std::move(next);
    }
}
// Count all arrivals independently, by the last axis and eligibility of
// a second opposite turn. The main enumerator traverses paths backwards.
vector<L> counts(U n){
    if(!n)return sizes;
    vector<DP> v(N);
    for(U i=0;i<N;i++)v[i].n=sizes[i];
    for(U d=1;d<=n;d++){
        vector<DP> w(N);
        parallel(N,[&](U j){
            for(auto a:incoming[j]){
                auto& p=v[a.from];auto& b=w[j];
                U m=a.m&7,t=renameMove[a.g][a.m]&7;
                L first=p.n-(reduce?p.axis[axisId[m]]:0);
                L num=first+(reduce?p.allowed[m]:0);
                b.n+=num;b.axis[axisId[t]]+=num;
                if(m<opposite[m])b.allowed[opposite[t]]+=first;
            }
        });
        v.swap(w);
    }
    vector<L> out=sizes;
    for(U i=0;i<N;i++)out[i]+=v[i].n;
    L expected=accumulate(sizes.begin(),sizes.end(),L(0))*(1+(reduce?normal[n]:(1u<<(4*n))));
    check(accumulate(out.begin(),out.end(),L(0))==expected,"continuation mass");
    return out;
}
void graph(){
    auto& index=as_const(edgeId);
    vector<U> outgoing(N*variants.size());
    parallel(N,[&](U e){
        for(U i=0;i<variants.size();i++){
            Edge raw;auto& t=variants[i].t;
            for(int j=0;j<12;j++)raw[j]=t[edges[e][j]];
            auto [x,g]=canonical(raw);
            outgoing[e*variants.size()+i]=(index.at(edgeCode(x))<<10)|g;
        }
    });
    for(U e=0;e<N;e++)for(B i=0;i<variants.size();i++){
        U x=outgoing[e*variants.size()+i];
        incidence[x>>10].push_back({e,S(x&1023),i});
    }
    for(U f=0;f<N;f++){
        L mass=0;
        for(auto a:incidence[f])mass+=48/orderH[a.src];
        check(mass*orderH[f]==48*variants.size(),"incidence mass");
    }
}
void predict(){
    leftCounts=counts(ltail);
    probes=ltail==rtail?leftCounts:counts(rtail);
    L l=0,r=0;
    for(U f=0;f<N;f++){
        for(auto a:incidence[f])builds[f]+=leftCounts[a.src];
        l+=builds[f];r+=probes[f];
    }
    check(l==variants.size()*accumulate(leftCounts.begin(),leftCounts.end(),L(0)),"lost incidence");
    cout<<"totals "<<N<<" "<<l<<" "<<r<<" "<<*max_element(builds.begin(),builds.end())<<" "<<*max_element(probes.begin(),probes.end())<<" "<<seconds()<<endl;
}
struct Route{
    array<Link,4> a;
    U n;
    bool ok()const{
        bool pair=false;
        for(U j=1;j<n;j++){
            auto& l=a[j-1];
            U first=l.m&7,here=renameMove[l.g][l.m]&7,next=a[j].m&7;
            if(here==next)return false;
            if(next==opposite[here]){
                if(pair||first>opposite[first])return false;
                pair=true;
            } else pair=false;
        }
        return true;
    }
    L word(const Lift& x)const{
        L w=x.word&wordmask;U d=x.word>>60;
        for(U j=0;j<n;j++)w=append(w,d++,a[j]);
        return w|(L(d)<<60);
    }
};
template<class F>inline bool routes(U e,Route& p,U n,F& fn){
    if(!n)return !ball[e].empty()&&(!reduce||p.ok())&&fn(p,ball[e]);
    for(auto l:incoming[e]){
        p.a[n-1]=l;
        if(routes(l.from,p,n-1,fn))return true;
    }
    return false;
}
template<class F>bool visit(U e,U n,F fn){
    Route p{};
    if(routes(e,p,0,fn))return true;
    if(!n)return false;
    p.n=n;return routes(e,p,n,fn);
}
pair<L,S> normalized(U f,L x){
    L best=x;S h=0;
    for(auto g:ties[f]){
        L y=applyRow(x,{f,g,16});
        if(y<best){best=y;h=g;}
    }
    return {best,h};
}
using Label=pair<U,L>;
Label ordinary(const State& x){
    Edge raw;copy_n(x.begin()+24,12,raw.begin());
    auto [a,g]=canonical(raw);U f=edgeId.at(edgeCode(a));
    return {f,normalize(f,pack(mul(col[g],mul(x,pos[g]))))};
}
struct Proof{L word;S tie;S g;B v;B k;};
State lifted(L w){return permutation(w&wordmask,w>>60);}
State direct(const Proof& q,bool left){
    State t=left?variants[q.v].t:solved;
    if(left&&q.k){
        S root=cornerId.at(cornerCode(solved));
        auto& c=corners[targetPose(q.v,q.k)[root]];
        copy(c.begin(),c.end(),t.begin());
    }
    State x=mul(t,lifted(q.word));
    x=mul(col[q.g],mul(x,pos[q.g]));
    return mul(col[q.tie],mul(x,pos[q.tie]));
}

// Both sides use the same site-level transform. On the right T is solved.
struct CentrePlan{
    alignas(16) B label[32]{},index[32]{};
#ifdef __AVX2__
    __m256i s0,s1,l0,l1;
    static __m256i both(const B* p){
        return _mm256_broadcastsi128_si256(_mm_loadu_si128((const __m128i*)p));
    }
    static __m256i select(__m256i a,__m256i b,__m256i i){
        auto alt=_mm256_sub_epi8(i,_mm256_set1_epi8(16));
        return _mm256_or_si256(_mm256_shuffle_epi8(a,_mm256_add_epi8(i,_mm256_set1_epi8(112))),
                               _mm256_shuffle_epi8(b,alt));
    }
#endif
    void init(const Route& p,const State& t,S g){
        State a=moves[16],b=a;
        for(U j=0;j<p.n;j++){
            auto l=p.a[j];
            a=mul(A[l.g],a);
            b=mul(b,mul(moves[l.m],pos[l.g]));
        }
        for(int j=0;j<24;j++){
            label[j]=digit[col[g][t[a[j+36]]]-36];
            index[j]=b[pos[g][59-j]]-36;
        }
#ifdef __AVX2__
        auto i=_mm256_loadu_si256((const __m256i*)index);
        s0=_mm256_add_epi8(i,_mm256_set1_epi8(112));
        s1=_mm256_sub_epi8(i,_mm256_set1_epi8(16));
        l0=both(label);l1=both(label+16);
#endif
    }
    inline L run(const Sites& v)const{
#ifdef __AVX2__
        __m256i low=both(v.data());
        __m256i high=_mm256_broadcastsi128_si256(_mm_loadl_epi64((const __m128i*)(v.data()+16)));
        auto ids=_mm256_or_si256(_mm256_shuffle_epi8(low,s0),_mm256_shuffle_epi8(high,s1));
        auto y=select(l0,l1,ids);
        auto a=_mm256_maddubs_epi16(y,_mm256_set1_epi32(0x40100401));
        auto b=_mm256_madd_epi16(a,_mm256_set1_epi16(1));
        auto c=_mm_packus_epi32(_mm256_castsi256_si128(b),_mm256_extracti128_si256(b,1));
        return L(_mm_cvtsi128_si64(_mm_packus_epi16(c,c)))&MASK;
#else
        L z=0;
        for(U i=0;i<24;i++)z|=L(label[v[index[i]]])<<(2*i);
        return z;
#endif
    }
};
struct Report{
    U f;L l=0,r=0,matched=0;Proof x{},y{};
    bool hit=false;double elapsed=0;
};
template<bool left,class F>bool rows(U f,Inc inc,F fn,U target=0){
    const auto& t=left?variants[inc.v].t:solved;
    return visit(inc.src,left?ltail:rtail,[&](const Route& p,const vector<Lift>& v){
        CentrePlan plan;plan.init(p,t,inc.g);
        for(auto& x:v){
            S c=x.row>>48;
            for(U i=0;i<p.n;i++){
                auto a=p.a[i];c=symCorner[a.g][moveCorner[a.m][c]];
            }
            if constexpr(left)c=symCorner[inc.g][targetPose(inc.v,target)[c]];
            L raw=(L(c)<<48)|plan.run(x.site);
            auto norm=orderH[f]==1?pair<L,S>{raw,0}:normalized(f,raw);
            L key=norm.first;S tie=norm.second;
            auto proof=[&](){return Proof{p.word(x),tie,inc.g,inc.v,B(left?target:0)};};
            if(compareAll){
                auto z=direct(proof(),left);
                check(edgeOf(z)==f&&pack(z)==key,"site transform mismatch");
            }
            if(fn(key,proof))return true;
        }
        return false;
    });
}
// All three targets have identical noncorner sites in each orientation.
array<Report,3> one(U f,U mask){
    array<Report,3> out={Report{f},Report{f},Report{f}};
    if(!builds[f]||!probes[f])return out;
    constexpr L cap=1u<<23;
    auto& jobs=incidence[f];size_t at=0;
    thread_local array<Keys,3> tables;
    while(at<jobs.size()&&mask){
        size_t end=at;L size=0;
        do{size+=leftCounts[jobs[end++].src];}while(end<jobs.size()&&size+leftCounts[jobs[end].src]<=cap);
        check(size<=4*cap,"single left incidence too large");
        if(size){
            U active=mask;
            for(U k=0;k<3;k++)if(active>>k&1){
                auto& table=tables[k];table.clear(size);L n=0;
                for(size_t j=at;j<end;j++)rows<true>(f,jobs[j],[&](L x,auto){
                    ++n;table.insert(x);return false;
                },k);
                check(n==size,"build count");out[k].l+=n;
            }
            L n=0;
            rows<false>(f,{f,0,0},[&](L x,auto witness){
                ++n;
                for(U k=0;k<3;k++)if((mask>>k&1)&&tables[k].has(x)){
                    out[k].hit=true;out[k].y=witness();out[k].matched=x;
                    mask&=~(1u<<k);
                }
                return !mask;
            });
            for(U k=0;k<3;k++)if(active>>k&1){
                out[k].r+=n;
                if(out[k].hit){
                    bool found=false;
                    for(size_t j=at;j<end&&!found;j++)found=rows<true>(f,jobs[j],[&](L x,auto witness){
                        if(x!=out[k].matched)return false;
                        out[k].x=witness();return true;
                    },k);
                    check(found&&direct(out[k].x,true)==direct(out[k].y,false),"positive reconstruction");
                }else check(n==probes[f],"probe count");
            }
        }
        at=end;
    }
    for(U k=0;k<3;k++)if((mask>>k&1))check(out[k].l==builds[f]&&out[k].r>=probes[f]&&out[k].r%probes[f]==0,"incomplete bucket");
    return out;
}
void load(){
    ifstream f("model",ios::binary);
    read(f,solved);read(f,D);read(f,moves);read(f,corners);
    for(int g=0;g<G;g++){read(f,pos[g]);read(f,col[g]);}
    for(U i=0;i<N;i++){read(f,edges[i]);read(f,orderH[i]);}
    read(f,control);
    check(f.peek()==EOF,"model size");
    ifstream v("candidate",ios::binary);
    read(v,rot);read(v,A);read(v,original);
    B n;read(v,n);check(n>=1&&n<=48,"image count");variants.resize(n);
    for(U j=0;j<n;j++){
        auto& i=variants[j];read(v,i.t);read(v,i.pose);
        for(auto& p:otherPose[j])read(v,p);
    }
    check(v.peek()==EOF,"candidate size");
    buildMoves();buildGraph();setup();graph();
    cout<<"setup "<<variants.size()<<" "<<seconds()<<endl;
}
void printProof(const Proof& p){
    cout<<" "<<U(p.v)<<" "<<p.g<<" "<<p.tie<<" "<<(p.word>>60)<<" "<<(p.word&wordmask);
}
// Compare both complete endpoint sets with direct framed words.
void brute(set<Label>& out,State t,int d){
    out.insert(ordinary(t));
    if(d)for(int i=0;i<16;i++)brute(out,mul(t,moves[i]),d-1);
}
void audit(){
    check(base+max(ltail,rtail)<=4,"audit depth");
    set<Label> l,r,b1,b2;
    for(auto& a:rot){
        brute(b1,mul(original,a),base+ltail);
        brute(b2,mul(solved,a),base+rtail);
    }
    for(U f=0;f<N;f++){
        for(auto i:incidence[f])if(leftCounts[i.src])rows<true>(f,i,[&](L x,auto){l.emplace(f,x);return false;});
        if(probes[f])rows<false>(f,{f,0,0},[&](L x,auto){r.emplace(f,x);return false;});
    }
    check(l==b1&&r==b2,"framed endpoint sets differ");
    cout<<"audit "<<l.size()<<" "<<r.size()<<endl;
}

int run(int argc,char** argv){
    check(argc==10,"usage multi base leftSuffix rightSuffix threads mode start count stride mask");
    base=stoul(argv[1]);ltail=stoul(argv[2]);rtail=stoul(argv[3]);threads=stoi(argv[4]);
    string mode=argv[5];
    compareAll=mode=="audit";
    reduce=mode!="raw";
    check(reduce?(compareAll||mode=="normal"||mode=="replay"):true,"mode");
    size_t begin=stoull(argv[6]),count=stoull(argv[7]),stride=stoull(argv[8]);
    U initial=stoul(argv[9]);check(initial>0&&initial<8,"target mask");
    check(base<=8&&ltail<=4&&rtail<=4&&max(ltail,rtail)<=base+1,"split");
    check(threads>0&&threads<=32&&begin<N&&stride>=1&&stride<=N&&count<=N&&count>0,"range");
    check((count-1)*stride+begin<N,"overflow range");
    cout<<"config "<<base<<" "<<ltail<<" "<<rtail<<" "<<threads<<" "<<mode<<" "<<begin<<" "<<count<<" "<<stride<<" "<<initial<<endl;
    load();fillBall();predict();
    if(compareAll)audit();
    compareAll=compareAll||mode=="replay";
    atomic<U> remaining{initial},cursor{0};
    mutex lock;
    double t=seconds();L nl=0,nr=0;U done=0;
    ofstream receipts("buckets.tsv",ios::binary);
    receipts.exceptions(ios::badbit|ios::failbit);
    auto work=[&](){
        while(remaining.load()){
            U j=cursor++;if(j>=count)break;
            U f=begin+stride*j,mask=remaining.load();if(!mask)break;
            auto q=one(f,mask);
            lock_guard<mutex> hold(lock);
            for(U k=0;k<3;k++)if(mask>>k&1){
                if(q[k].hit){
                    if(remaining.load()>>k&1){
                        cout<<"meet "<<k<<" "<<f<<" "<<q[k].matched;
                        printProof(q[k].x);printProof(q[k].y);cout<<endl;
                        remaining.fetch_and(~(1u<<k));
                    }
                }else{
                    receipts<<f<<"\t"<<k<<"\t"<<builds[f]<<"\t"<<probes[f]
                            <<"\t"<<q[k].l<<"\t"<<q[k].r<<"\n";
                    nl+=q[k].l;nr+=q[k].r;
                }
            }
            done++;
            if(done%1024==0){receipts.flush();cout<<"progress "<<done<<" "<<remaining.load()<<" "<<seconds()-t<<endl;}
        }
    };
    vector<thread> workers;
    for(int j=0;j<threads;j++)workers.emplace_back(work);
    for(auto& x:workers)x.join();
    receipts.close();
    check(!remaining||done==count,"incomplete");
    rusage usage{};check(!getrusage(RUSAGE_SELF,&usage),"rss");
    cout<<"finish "<<remaining.load()<<" "<<done<<" "<<nl<<" "<<nr<<" "<<seconds()-t<<" "<<usage.ru_maxrss<<endl;
    return 0;
}
}
int main(int argc,char** argv)try{return exact::run(argc,argv);}
catch(const exception& e){cerr<<"failed: "<<e.what()<<endl;return 1;}
