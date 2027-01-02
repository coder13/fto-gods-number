// Overlap of the two choices of final checkerboard. All actions here
// are ordinary permutations of the 12 centre sites on side B.
#define GLOBAL_CHECKER_CELLS_LIBRARY
#include "global_checker_cells.cpp"

namespace cross {
using namespace mass;
using cells::Wide;
constexpr U G=11520;
vector<E> gen;
Table<L> scoreByCoset;

void measureGroup(){
    Table<U> index;
    for(U i=0;i<G;i++)ck(index.emplace(pack(onB[i]),i).second,"B action not faithful");
    for(int f:F[0])gen.push_back(restrictTo(mv[f],Bset));
    auto mul=[](const E& a,const E& b){return product(a,b);};
    vector<U> type(G,G),reps,num;
    for(U r=0;r<G;r++)if(type[r]==G){
        U k=reps.size();
        reps.push_back(r);
        vector<U> q{r};type[r]=k;
        for(U i=0;i<q.size();i++)for(E a:gen){
            U t=index.at(pack(mul(mul(inverse(a),onB[q[i]]),a)));
            if(type[t]==G){type[t]=k;q.push_back(t);}
            ck(type[t]==k,"conjugacy class overlap");
        }
        num.push_back(q.size());
        ck(G%num.back()==0,"conjugacy class order");
    }
    // Count commutators landing on one specific element per class.
    // For u^-1 v^-1 u v = c we need v^-1 u v = u c.
    // Each successful u allows G/|class(u)| choices of v.
    vector<L> kernel;
    L check=0;
    cout<<"sizes";for(auto n:num)cout<<" "<<n;cout<<endl;
    cout<<"reps";
    for(U r:reps){
        cout<<" ";
        for(B j:corner(H[0].core[r]))cout<<char('a'+j);
    }
    cout<<endl;
    for(U k=0;k<reps.size();k++){
        L ok=0;
        for(U i=0;i<G;i++)
            if(type[index.at(pack(mul(onB[i],onB[reps[k]])))]==type[i])ok+=G/num[type[i]];
        kernel.push_back(ok);check+=ok*num[k];
    }
    ck(check==L(G)*G,"commutator mass");
    cout<<"kernel";for(L v:kernel)cout<<" "<<v;cout<<endl;
    for(U r:reps){
        vector<L> row(num.size());
        for(U i=0;i<G;i++)
            row[type[index.at(pack(mul(onB[r],onB[i])))]]+=kernel[type[i]];
        ck(accumulate(row.begin(),row.end(),L(0))==check,"operator mass");
        cout<<"matrix";for(L v:row)cout<<" "<<v;cout<<endl;
    }
}

// Each left coset V(G)*p is specified by the six pairs pulled
// back through p, and the parity of their labels in occurrence order.
// Among even permutations preserving the pairing, 6!/2 * 2^5=G
// also preserve this parity. Verify the full subgroup explicitly.
constexpr E pairs={0,1,2,3,4,2,3,1,5,0,4,5};
int sign(E p){
    int parity=0;
    for(int i=0;i<12;i++)for(int j=0;j<i;j++)parity^=p[i]<p[j];
    return parity;
}
L coset(E p){
    int seen[6]{},n=0;
    L k=0;
    for(auto i:p){
        U b=pairs[i];
        if(!seen[b])seen[b]=++n;
        k=(k<<3)|seen[b];
    }
    int parity=0;
    for(int i=0;i<6;i++)for(int j=0;j<i;j++)parity^=seen[i]<seen[j];
    return k*2+parity;
}
// The V-orbit of each B row has size G/g, g its stabilizer.
// Score for v = sum over V-orbits of g times the squared number
// of rows S V(z) v in that orbit.
struct OrbitScore {
    Table<U> part;
    vector<U> weight;
    vector<E> S;
    void init(){
        for(auto v:onB){
            ck(!sign(v)&&coset(v)==coset(unit),"B group pairing");
            S.push_back(product(E{0,0,0,1,1,1,2,2,2,3,3,3},v));
        }
        ck(set<E>(S.begin(),S.end()).size()==G,"B source injection");
        part.reserve(369600);
        E a{};int used[4]{};
        auto list=[&](auto&& visit,int i)->void{
            if(i==12){
                if(part.count(pack(a)))return;
                U start=part.size(),idx=weight.size();
                for(auto v:onB)part.emplace(pack(product(a,v)),idx);
                U n=part.size()-start;
                ck(n&&G%n==0,"B orbit size");weight.push_back(G/n);
                return;
            }
            for(B c=0;c<4;c++)if(used[c]<3){
                a[i]=c;used[c]++;visit(visit,i+1);used[c]--;
            }
        };
        list(list,0);
        ck(part.size()==369600&&weight.size()==66,"B orbit partition");
    }
    L operator()(E v)const{
        vector<U> counts(weight.size());
        for(E a:S)counts[part.at(pack(product(a,v)))]++;
        L sum=0;
        for(U i=0;i<counts.size();i++)sum+=L(weight[i])*counts[i]*counts[i];
        ck(sum<=L(G)*G,"score range");
        return sum;
    }
};
// Independent of both the double-coset shortcut and the moment calculation.
// Enumerate all 20790*11520 colour-row images and check every trit lookup
// by explicit membership in the corner subgroup.
void auditCosets(const vector<E>& row,const Table<U>& index,const vector<E>& shifts,
                 const OrbitScore& score,const Table<L>& value){
    cells::prepareIndex();
    vector<U> types(369600);
    for(auto [v,t]:score.part){
        E a{};
        L x=v;
        for(int i=11;i>=0;i--){a[i]=x&15;x>>=4;}
        types[cells::rank24(cells::code(a))]=t;
    }
    Table<U> subgroup;
    for(U i=0;i<G;i++)subgroup.emplace(pack(onB[i]),i);
    vector<E> undo;
    for(auto r:row)undo.push_back(inverse(r));
    L checked=0;
    for(E r:row){
        vector<U> bins(score.weight.size());
        cells::Perm action(r);
        for(E source:score.S)++bins[types[action.apply(cells::Perm::input(source))]];
        L s=0;
        for(U i=0;i<bins.size();i++)s+=L(bins[i])*bins[i]*score.weight[i];
        ck(s==value.at(coset(r)),"direct score census");
        for(auto b:shifts){
            E v=product(r,b);
            auto h=product(v,undo[index.at(coset(v))]);
            ck(subgroup.count(pack(h)),"trit transporter");
            checked++;
        }
    }
    cerr<<"direct scores "<<row.size()*G<<" transporters "<<checked<<endl;
}

void scores(bool audit){
    OrbitScore score;score.init();
    ck(colors(sol,Bset)==E{0,0,0,1,1,1,2,2,2,3,3,3},"B solved row");
    // Orbit under right multiplication by V. Both left and right
    // multiplication preserve score, so fill one double coset at once.
    Table<L> value;
    vector<E> row{unit};
    vector<E> gens,shifts;
    for(auto m:mv)gens.push_back(restrictTo(m,Bset));
    for(auto b:H[1].trits)shifts.push_back(restrictTo(b,Bset));
    for(auto r:rot){
        auto t=restrictTo(r,Bset);
        for(auto g:gen)
            ck(coset(product(product(inverse(t),g),t))==coset(unit),"frame normalizer");
    }
    for(auto v:gens)ck(!sign(v),"move parity");
    for(auto v:shifts)ck(!sign(v),"trit parity");
    Table<U> index;index.emplace(coset(unit),0);
    for(U i=0;i<row.size();i++)for(auto g:gens){
        E v=product(row[i],g);
        if(index.emplace(coset(v),row.size()).second)row.push_back(v);
    }
    ck(row.size()==20790,"left coset census");
    for(auto r:row)if(!value.count(coset(r))){
        auto s=score(r);
        vector<E> q{r};
        value.emplace(coset(r),s);
        for(U i=0;i<q.size();i++)for(auto g:gen){
            E t=product(q[i],g);
            auto [it,ok]=value.emplace(coset(t),s);
            if(ok)q.push_back(t);
            ck(it->second==s,"double coset score");
        }
        ck(score(q.back())==s,"independent double coset check");
        cout<<"double "<<q.size()<<" "<<s<<endl;
    }
    E best{};L high=0;
    map<L,U> dist;
    for(auto r:row){
        L sum=0;
        for(E b:shifts)sum+=value.at(coset(product(r,b)));
        scoreByCoset.emplace(coset(r),sum);
        ++dist[sum];
        if(sum>high){high=sum;best=r;}
    }
    L direct=0;
    for(E b:shifts)direct+=score(product(best,b));
    ck(direct==high,"direct trit maximum");
    if(audit)auditCosets(row,index,shifts,score,value);
    cout<<"scores "<<value.size()<<" "<<dist.size()<<" "<<dist.begin()->first<<" "<<high<<endl;
}

void moments(){
    sort(all.begin(),all.end(),[](const auto& x,const auto& y){
        if(x.group!=y.group)return x.group<y.group;
        return x.v==y.v?x.d<y.d:x.v<y.v;
    });
    L count[9]{},square[9]{},groups=0;
    Wide weighted[9]{};
    for(size_t i=0,end;i<all.size();i=end){
        U mult=multiplier(all[i].group/256);
        U h=orbits[all[i].group%256].stab.size();
        ck(mult,"missing edge symmetry");
        L by[9]{},trits[9]{};
        for(end=i;end<all.size()&&all[end].group==all[i].group;end++){
            if(end!=i&&all[end].v==all[end-1].v)continue;
            ++by[all[end].d];
            trits[all[end].d]+=scoreByCoset.at(coset(all[end].v));
        }
        L m=0,score=0;
        for(int d=0;d<=maxd;d++){
            m+=by[d];
            score+=trits[d];
            count[d]+=by[d]*mult;
            square[d]+=m*m*h*mult;
            weighted[d]+=Wide(m)*score*h*mult;
        }
        groups++;
    }
    for(int d=0;d<=maxd;d++)
        cout<<"moment "<<d<<" "<<count[d]<<" "<<square[d]<<" "
            <<cells::decimal(weighted[d])<<endl;
    cout<<"groups "<<groups<<endl;
}
void run(int depth,bool audit){
    cells::elapsed();setup();
    mass::reduce=true;maxd=min(depth,7);
    initialize();
    measureGroup();
    scores(audit);
    if(!depth)return;
    maxd=depth;
    if(audit)dfs(id,-1,0);
    else {
        cells::prepareRotations();emit(id,0);
        for(int i:F[1])for(int m:{i,i+8})cells::generate(mv[m],m,1);
    }
    cerr<<"middles "<<all.size()<<" "<<cells::elapsed()<<endl;
    moments();
    cerr<<"done "<<cells::elapsed()<<endl;
}
}
int main(int argc,char**argv)try{
    ck(argc==2||(argc==3&&string(argv[2])=="--audit"),"depth [--audit]");int d=stoi(argv[1]);
    ck(d==0||(d>=2&&d<=8),"depth");
    cross::run(d,argc==3);
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
