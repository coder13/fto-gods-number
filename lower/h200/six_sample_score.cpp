#include <map>
// Exact endpoint masses of normal words, followed by a heuristic hit model.
#define PACKED_LIBRARY
#include "twist_packed.cpp"
#include <cmath>
using V=vector<int64_t>;
vector<array<U,16>> pairsByAxis(N);
State roots[8];
void prepare(const char* path){
    threads=1;
    ifstream f(path);
    for(U i=0;i<N;++i){
        string e;int h;f>>e>>h;
        check(f&&e.size()==12,"bad edge");
        for(int j=0;j<12;++j)edges[i][j]=24+string("0123456789ab").find(e[j]);
        orderH[i]=h;
    }
    cin.read((char*)moves,sizeof moves);
    for(int i=0;i<G;++i){cin.read((char*)pos[i].data(),60);cin.read((char*)col[i].data(),60);}
    cin.read((char*)roots,sizeof roots);
    buildGraph();
    vector<State> pairMoves;
    for(int i=0;i<16;i++)for(int j=0;j<16;j++)if((i%8)<(j%8)){
        State p,q;
        for(int k=0;k<60;k++){p[k]=moves[i][moves[j][k]];q[k]=moves[j][moves[i][k]];}
        if(p==q)pairMoves.push_back(p);
    }
    check(pairMoves.size()==16,"opposite count");
    for(U e=0;e<N;e++)for(int i=0;i<16;i++){
        Edge a;
        for(int j=0;j<12;j++)a[j]=edges[e][pairMoves[i][24+j]-24];
        pairsByAxis[e][i]=edgeId.at(edgeCode(canonical(a).first));
    }
}
V turns(const V& a){
    V b(N);
    for(U e=0;e<N;e++)for(auto m:incoming[e])b[e]+=a[m.from];
    return b;
}
struct Row {U e,f;double build,probes,uniqueL,uniqueR;};
void report(vector<Row>& tasks,const char* desc){
    cout<<desc<<" jobs "<<tasks.size()<<endl;
    double build=0,probes=0,expected=0,raw=0;
    int n=0;
    for(auto r:tasks){
        build+=r.build;probes+=r.probes;
        constexpr double space=11520.*369600*369600;
        expected+=r.uniqueL*r.uniqueR/space;
        raw+=r.build*r.probes/space;
        n++;
        if(n==128||n==512||n==2048||n==8192||n==int(tasks.size()))
            cout<<n<<" build "<<build<<" probes "<<probes<<" raw "<<raw<<" shell "<<expected
                <<" P "<<-expm1(-expected)<<" score_per_B "<<expected*1e9/(probes+3*build)<<endl;
    }
}
int main(int argc,char**argv){
    check(argc==2,"args");prepare(argv[1]);
    vector<V> w(13,V(N));
    // Normal words are alternating blocks from the four opposite axes.
    // A block including identity has B_i=(I+xA_i)(I+xA'_i), where
    // A_i sums the two senses of a face. A_i^2=A_i+2I, so the
    // inverse block denominator is D=(1+x-2x^2)^2. The full word
    // series W has inverse sum_i B_i^-1 - 3I (decompose by last axis).
    // Consequently D W^-1=I+(2I-S)x+(13I-S+T)x^2+12Ix^3-12Ix^4
    // where S sums all singles and T all commuting double turns.
    // Both operators descend to edge orbits. Check total mass at each n.
    int D[]={1,2,-3,-4,4};
    for(int n=0;n<=12;++n){
        V c(N);
        if(n<=4)c[0]=D[n];
        if(n>=1){
            V b=w[n-1];
            for(U i=0;i<N;i++) {
                c[i]-=2*w[n-1][i];
                if(n>=2){
                    b[i]+=w[n-2][i];c[i]-=13*w[n-2][i];
                    for(U y:pairsByAxis[i])c[y]-=w[n-2][i];
                }
                if(n>=3)c[i]-=12*w[n-3][i];
                if(n>=4)c[i]+=12*w[n-4][i];
            }
            auto v=turns(b);
            for(U i=0;i<N;i++)c[i]+=v[i];
        }
        int64_t ref=0;cin>>ref;
        check(accumulate(c.begin(),c.end(),int64_t(0))==ref&&*min_element(c.begin(),c.end())>=0,"normal mass");
        w[n].swap(c);
    }
    auto left=turns(turns(w[9])),right=turns(left);
    double scale=254942326./12550754304.;
    // Placeholder deduplication factors, anchored near the shell-nine
    // ratio 0.975. Do not interpret the resulting Poisson statistic
    // as a calibrated probability for any particular puzzle position.
    constexpr double sc11=0.96/48,sc12=0.95/48;
    vector<Row> single,all;
    vector<array<int,2>> counts(N);
    for(U e=0;e<N;e++)if(orderH[e]==1){
        for(U i=0;i<8;i++){
            Edge x;
            for(int j=0;j<12;j++)x[j]=roots[i][edges[e][j]];
            U f=edgeId.at(edgeCode(canonical(x).first));
            if(orderH[f]!=1)continue;
            Row r{e,f,scale*left[e],scale*right[f],sc11*w[11][e],sc12*w[12][f]};
            all.push_back(r);
            counts[f][1]++;
            if(i==0){single.push_back(r);counts[f][0]++;}
        }
    }
    for(int i=0;i<2;i++){map<int,U> hist;for(auto x:counts)hist[x[i]]++;
        for(auto [j,k]:hist)cout<<i<<" multiplicity "<<j<<" n "<<k<<endl;}
    sort(single.begin(),single.end(),[](auto& a,auto& b){return a.build>b.build;});
    report(single,"single");
    auto score=[](const Row& a){return a.uniqueL*a.uniqueR/(3*a.build+a.probes);};
    auto rank=[&](auto& a,auto& b){return score(a)>score(b);};
    sort(single.begin(),single.end(),rank);report(single,"ranked");
    // Reuse left table instead, streaming all corresponding right buckets
    // with inverse center and corner maps.
    vector<Row> starts(N);
    for(auto x:all){
        auto& s=starts[x.e];
        s.e=x.e;s.f=x.f;s.build=x.build;s.probes+=x.probes;s.uniqueL=x.uniqueL;s.uniqueR+=x.uniqueR;
    }
    starts.erase(remove_if(starts.begin(),starts.end(),[](auto& r){return !r.build;}),starts.end());
    sort(starts.begin(),starts.end(),rank);report(starts,"all_lifts_reuse_left");
    vector<Row> used(N);
    for(auto x:all){
        auto& s=used[x.f];
        s.e=x.e;s.f=x.f;s.build+=x.build;s.probes=x.probes;s.uniqueL+=x.uniqueL;s.uniqueR=x.uniqueR;
    }
    used.erase(remove_if(used.begin(),used.end(),[](auto& r){return !r.build;}),used.end());
    sort(used.begin(),used.end(),rank);report(used,"all_lifts_grouped");
}
