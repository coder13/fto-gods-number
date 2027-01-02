// Two-turn family products with small exceptions. Compare two independent
// directions of the corner transport on exactly the same route sets.
#define FTO_TRACE_ONLY
#include "global_inverse.cpp"
#include <chrono>
#include <sstream>
#include <set>
#include <tuple>
using Clock = chrono::steady_clock;
static double ms(Clock::time_point start){
    return chrono::duration<double,milli>(Clock::now()-start).count();
}
struct Source {
    Body base;
    vector<U> stab;
    vector<U> gaps;
    Mask missing{};
};
static vector<Source> sources;
static Indices inverseAction[G];
struct Route {
    unsigned root;
    B a,b;
    U g;
    U forward(U i)const{return act[g][turns[b][turns[a][i]]];}
    bool fails(U i)const{
        U k=turns[a^8][turns[b^8][inverseAction[g][i]]];
        return sources[root].missing[k];
    }
};
struct Family {vector<Route> routes;};
static map<Body,Family> targets;
static set<Body> prior;
static void loadInput(const char* path,const char* known){
    for(unsigned g=0;g<G;g++)for(U i=0;i<N;i++)inverseAction[g][act[g][i]]=i;
    ifstream in(path),complete(known);
    string line,k,indices;
    check(bool(getline(in,line)),"header");
    while(getline(in,line)){
        istringstream row(line);
        unsigned reps,added,count;
        check(bool(row>>reps>>added>>count>>k>>indices),"priority format");
        Source s;
        s.base=readhex<36>(k);
        check(canon(s.base).first==s.base,"uncanonical source");
        s.stab=stabilizer(s.base);
        replace(indices.begin(),indices.end(),',',' ');
        istringstream gaps(indices);
        unsigned i,n=0;
        while(gaps>>i){
            check(i<N&&!s.missing[i],"corner representative");
            ++n;
            for(auto g:s.stab){
                U j=act[g][i];
                if(!s.missing[j]){s.missing[j]=1;s.gaps.push_back(j);}
            }
        }
        check(gaps.eof()&&n==reps&&count==s.gaps.size(),"gap count");
        sources.push_back(std::move(s));
    }
    check(sources.size()==82,"sources");
    while(getline(complete,line)){
        istringstream row(line);
        check(bool(row>>k)&&prior.insert(readhex<36>(k)).second,"duplicate baseline");
    }
    check(prior.size()==1752,"baseline size");
    for(auto& c:corners)for(auto x:c)check(x<8,"corner colour");
}
static void build(unsigned count){
    targets.clear();
    for(unsigned r=0;r<count;r++){
        auto& s=sources[r];
        check(prior.count(s.base),"unknown root");
        for(B a=0;a<16;a++){
            Body x=moved(s.base,a);
            // Every source already has budget 22. Its one-turn neighbours
            // are fully solved even for corner indices in the 21-turn gaps.
            check(prior.count(canon(x).first),"missing radius one");
            for(B b=0;b<16;b++){
                Body z=moved(x,b);
                auto y=canon(z).first;
                if(prior.count(y))continue;
                auto& f=targets[y];
                // A stabilizer of the destination gives another lift of
                // the same two moves. Include every transporter.
                for(U h:candidates(z))if(transformRow(z,h)==y)
                    f.routes.push_back({r,a,b,h});
            }
        }
    }
    for(auto& entry:targets){
        auto& v=entry.second.routes;
        check(!v.empty(),"no route");
        sort(v.begin(),v.end(),[](Route a,Route b){
            return make_tuple(sources[a.root].gaps.size(),a.root,a.a,a.b,a.g)<
                   make_tuple(sources[b.root].gaps.size(),b.root,b.a,b.b,b.g);
        });
    }
}
using Residual=vector<vector<U>>;
// A source stabilizer preserves the exception set. Precomposing a
// route by any of these actions leaves its image of that set unchanged.
using Signature=array<B,32>;
static Signature signature(Route r){
    Signature best;
    best.fill(255);
    for(U h:sources[r.root].stab){
        Signature s;
        for(unsigned i=0;i<24;i++)
            s[i]=group[h].p[moves[r.a][moves[r.b][group[r.g].p[i]]]];
        for(unsigned i=0;i<8;i++)s[24+i]=group[r.g].c[group[h].c[i]];
        best=min(best,s);
    }
    return best;
}
static void quotient(){
    for(auto& e:targets){
        auto& v=e.second.routes;
        set<pair<unsigned,Signature>> seen;
        vector<Route> keep;
        for(Route r:v)if(seen.emplace(r.root,signature(r)).second)keep.push_back(r);
        v.swap(keep);
    }
}
static Residual run(bool sparse,L& scans,bool symbolic=false){
    Residual result;
    result.reserve(targets.size());scans=0;
    for(auto& e:targets){
        auto& v=e.second.routes;
        auto& out=result.emplace_back();
        if(symbolic&&v.size()==1)continue;
        if(sparse){
            const auto& first=v.front();
            const auto& gaps=sources[first.root].gaps;
            out.reserve(gaps.size());
            for(U k:gaps)out.push_back(first.forward(k));
            scans+=gaps.size();
            for(auto it=v.begin()+1;it!=v.end()&&!out.empty();++it){
                scans+=out.size();
                out.erase(remove_if(out.begin(),out.end(),[&](U i){return !it->fails(i);}),out.end());
            }
        }else{
            // Forward union of covered corners. No inverse lookup here.
            Mask hit{};
            for(auto& route:v){
                auto& s=sources[route.root];
                for(U i=0;i<N;i++)if(!s.missing[i])hit[route.forward(i)]=1;
                scans+=N;
            }
            for(U i=0;i<N;i++)if(!hit[i])out.push_back(i);
        }
    }
    return result;
}
int main(int argc,char** argv)try{
    check(argc==3||argc==4,"priority.tsv complete.tsv [plan.tsv]");
    model();loadInput(argv[1],argv[2]);
    cout<<"anchors\tfamilies\troutes\tcorners\tunknown\tcomplete\tforward_tests\tsparse_tests"
          "\tunique_routes\tsingle_image\tlazy_tests\n";
    for(unsigned count:{1,2,5,10,20,82}){
        auto start=Clock::now();
        build(count);
        double setup=ms(start);
        L forward=0,sparse=0,left=0,complete=0,routes=0;
        auto t=Clock::now();
        auto expected=run(false,forward);
        double denseMs=ms(t);
        t=Clock::now();
        auto got=run(true,sparse);
        double sparseMs=ms(t);
        for(auto& v:got){
            left+=v.size();complete+=v.empty();
            sort(v.begin(),v.end());
        }
        check(got==expected,"incorrect residual");
        for(auto& e:targets)routes+=e.second.routes.size();
        t=Clock::now();
        quotient();
        double quotientMs=ms(t);
        L reducedTests=0;
        t=Clock::now();
        auto reduced=run(false,reducedTests);
        double reducedMs=ms(t);
        check(reduced==expected,"wrong quotient");
        L unique=0,single=0,lazy=0;
        t=Clock::now();
        for(auto& e:targets){
            auto& v=e.second.routes;
            unique+=v.size();
            if(v.size()==1)++single;
        }
        auto compact=run(true,lazy,true);
        double lazyMs=ms(t);
        size_t n=0;
        for(auto& e:targets){
            auto& v=e.second.routes;
            if(v.size()==1)
                for(U x:sources[v[0].root].gaps)compact[n].push_back(v[0].forward(x));
            sort(compact[n].begin(),compact[n].end());
            check(compact[n]==expected[n],"wrong intersection");
            ++n;
        }
        if(count==82&&argc==4){
            ofstream plan(argv[3]);
            plan<<"body\tmissing\troutes_root_a_b_symmetry\n";
            size_t index=0;
            for(auto& e:targets){
                for(B x:e.first)plan<<"0123456789abcdef"[x/16]<<"0123456789abcdef"[x%16];
                plan<<'\t'<<compact[index++].size()<<'\t';
                bool first=true;
                for(Route r:e.second.routes){
                    if(!first)plan<<' ';
                    first=false;
                    plan<<r.root<<','<<unsigned(r.a)<<','<<unsigned(r.b)<<','<<r.g;
                }
                plan<<'\n';
            }
            plan.close();check(bool(plan),"plan write");
        }
        cout<<count<<'\t'<<got.size()<<'\t'<<routes<<'\t'<<got.size()*N<<'\t'<<left<<'\t'
            <<complete<<'\t'<<forward<<'\t'<<sparse<<'\t'<<unique<<'\t'<<single<<'\t'<<lazy<<endl;
        cerr<<count<<" setup_ms "<<setup<<" forward_ms "<<denseMs<<" sparse_ms "<<sparseMs
            <<" quotient_ms "<<quotientMs<<" reduced_forward_ms "<<reducedMs
            <<" lazy_ms "<<lazyMs<<endl;
    }
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
