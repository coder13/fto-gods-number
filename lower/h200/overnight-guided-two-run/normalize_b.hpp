// Normalize the common-edge inputs by the B checkerboard core. A distinct
// normalized key cannot belong to the same B orbit as another key.
namespace bnorm {
using namespace many;
using Table=array<array<L,256>,6>;
vector<Table> lut;
vector<State> toHome;
vector<State> generators;
L multiplier=0;
U canonical_edges=0;
L normalized(L row){
    U c=row>>48;L v=row&((L(1)<<48)-1),out=0;
    for(U k=0;k<6;k++)out|=lut[c][k][(v>>(8*k))&255];
    return out;
}
State unpack(L row,U edge){
    State x{};
    U c=row>>48;check(c<C,"corner rank");
    copy(corners[c].begin(),corners[c].end(),x.begin());
    copy(edges[edge].begin(),edges[edge].end(),x.begin()+24);
    for(U i=36;i<60;i++)x[i]=alph[part(i)][(row>>(2*(59-i)))&3];
    return x;
}
void setupNorm(U initialEdge){
    auto begin=seconds();
    const U face[]={3,4,6,7,11,12,14,15};
    bool fixed[60]{};for(U i=24;i<36;i++)fixed[i]=true;
    for(U f:{3U,4U,6U,7U})for(U i=36+3*f;i<39+3*f;i++)fixed[i]=true;
    State unit;iota(unit.begin(),unit.end(),0);
    vector<State> core{unit};unordered_map<string,U> seen;
    auto str=[](const State& p,U n){return string(reinterpret_cast<const char*>(p.data()),n);};
    seen.emplace(str(unit,24),0);
    for(size_t i=0;i<core.size();i++){
        State p=core[i];
        for(U m:face){
            State a=moves[m];for(U j=0;j<60;j++)if(fixed[j])a[j]=j;
            State q=mul(p,a);auto [it,fresh]=seen.emplace(str(q,24),core.size());
            if(fresh)core.push_back(q);else check(core[it->second]==q,"B core projection collision");
        }
    }
    check(core.size()==C,"B core size");
    vector<State> reverse(C);vector<bool> found(C,false);
    for(const State& p:core){
        State y=mul(solved,p);U c=cornerId.at(cornerCode(y));
        check(!found[c],"B corner action not regular");found[c]=true;reverse[c]=inverse(p);
    }
    toHome=reverse;
    for(U m:face){
        State a=moves[m];for(U j=0;j<60;j++)if(fixed[j])a[j]=j;
        generators.push_back(a);
    }
    // The complementary factor acts faithfully on the 12 distinct edges.
    vector<State> trits{unit};unordered_map<string,U> tritSeen;
    tritSeen.emplace(string(reinterpret_cast<const char*>(unit.data()+24),12),0);
    for(size_t i=0;i<trits.size();i++)for(U m:face){
        State a=moves[m];for(U j=0;j<60;j++)if(!fixed[j])a[j]=j;
        State q=mul(trits[i],a);
        string k(reinterpret_cast<const char*>(q.data()+24),12);
        auto [it,fresh]=tritSeen.emplace(k,trits.size());
        if(fresh)trits.push_back(q);else check(trits[it->second]==q,"B trit projection collision");
    }
    check(trits.size()==81,"B trit factor");
    lut.resize(C);
    for(U c=0;c<C;c++){
        State p=inverse(reverse[c]);auto& t=lut[c];
        for(U k=0;k<6;k++)for(U b=0;b<256;b++){
            L v=0;
            for(U j=0;j<4;j++){
                U old=59-(4*k+j),to=p[old];
                check(to>=36&&to<60&&part(to)==part(old),"B center projection");
                v|=L((b>>(2*j))&3)<<(2*(59-to));
            }
            t[k][b]=v;
        }
    }
    // Count shortest B words through radius seven as permutations. Retain one
    // raw edge per project symmetry class, so these contributions cannot overlap.
    struct Item{State p;B d;};
    vector<Item> ball{{unit,0}};unordered_map<string,U> bs;
    bs.emplace(str(unit,36),0);
    map<L,pair<U,L>> raw; // raw edge code -> (canonical edge ID, multiplicity)
    for(size_t i=0;i<ball.size();i++){
        auto item=ball[i];Edge e;
        for(U j=0;j<12;j++)e[j]=edges[initialEdge][item.p[24+j]-24];
        L code=edgeCode(e);auto it=raw.find(code);
        if(it==raw.end()){
            auto [canon,g]=canonical(e);U dst=edgeId.at(edgeCode(canon));
            it=raw.emplace(code,make_pair(dst,L(0))).first;
        }
        it->second.second++;
        if(item.d==7)continue;
        for(U m:face){
            State q=mul(item.p,moves[m]);auto [j,fresh]=bs.emplace(str(q,36),ball.size());
            if(fresh)ball.push_back({q,B(item.d+1)});
            else check(ball[j->second].p==q,"B ball projection collision");
        }
    }
    check(ball.size()==283888,"B radius seven");
    map<U,pair<L,L>> chosen; // canonical ID -> (lowest raw code, its multiplicity)
    for(auto [rawCode,v]:raw){
        auto [dst,n]=v;if(orderH[dst]!=1)continue;
        auto it=chosen.find(dst);
        if(it==chosen.end()||rawCode<it->second.first)chosen[dst]={rawCode,n};
    }
    for(auto [dst,v]:chosen)multiplier+=v.second;
    canonical_edges=chosen.size();
    check(multiplier<=ball.size()&&multiplier>0,"edge weight");
    cerr<<"B_normalization_setup_s "<<seconds()-begin<<" core "<<core.size()
        <<" ball "<<ball.size()<<" raw_edges "<<raw.size()
        <<" selected_free_edge_classes "<<canonical_edges
        <<" per_orbit_weight "<<multiplier<<"\n";
}
void verify(L row,U edge){
    State x=unpack(row,edge);
    check(pack(x)==row,"unpack");
    State home=mul(x,toHome[row>>48]);
    check(equal(home.begin(),home.begin()+24,solved.begin()),"corner normalization");
    check((pack(home)&((L(1)<<48)-1))==normalized(row),"center normalization");
    for(const State& p:generators){
        L y=pack(mul(x,p));
        check(normalized(y)==normalized(row),"B generator invariance");
    }
}
}
