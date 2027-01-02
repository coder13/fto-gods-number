// Count the union of full-state certificates without materializing that union.
// Each palette bin fixes every centre colour. Unique edge fingerprints then
// certify singletons, even when the fingerprint is not injective.
#define PRODUCT_LIBRARY
#ifndef WAVE_STREAM
#include "family_wave_product.cpp"
#endif
#include <unordered_set>
#include <cstring>
using Names=array<B,8>;
using Row=array<B,36>; // edges, corners
using Hist=map<U,L>;
using Lane=array<B,24>;
using Key=array<B,16>;
static Lane laneAt(const State& x){
    Lane c;copy_n(x.begin(),24,c.begin());return c;
}
static Lane wanted(int choice){
    return laneAt(choice?moveState(solved,choice-1):solved);
}
static Key entry(U name,const Row& x){
    Key k{};
    for(int j=0;j<4;j++)k[j]=name>>(8*j);
    copy_n(x.begin(),12,k.begin()+4);
    return k;
}
static State label[12];
static B normalize[44][44];
static Names sites{36,37,38,41,39,40,42,43};
static void labels(){
    memset(normalize,255,sizeof normalize);
    for(int f=0;f<12;f++){
        for(int j=0;j<60;j++)label[f][solved[j]]=goal[f][j];
        for(int j=0;j<60;j++)check(label[f][solved[j]]==goal[f][j],"relabel");
        for(int a=0;a<4;a++)for(int b=0;b<4;b++)
            if(label[f][sites[a]]==36&&label[f][sites[b]]==37){
                check(normalize[sites[a]][sites[b]]==255,"free two-colour action");
                normalize[sites[a]][sites[b]]=f;
            }
    }
    for(int a=0;a<4;a++)for(int b=0;b<4;b++)if(a!=b)
        check(normalize[sites[a]][sites[b]]<12,"transitive two-colour action");
    for(auto& f:label)for(auto& g:label){
        State z{};for(B j:solved)z[j]=f[g[j]];
        check(find(begin(label),end(label),z)!=end(label),"label closure");
    }
}
static Names reps(const State& x){
    Names p;
    for(int i=0;i<8;i++){
        auto it=find(x.begin()+36,x.end(),sites[i]);
        check(it!=x.end(),"representative");p[i]=it-x.begin();
    }
    return p;
}
static vector<string> readList(istream& file,U n,int length){
    vector<string> a(n);
    for(auto& s:a){
        check(bool(file>>s),"list");if(s=="-")s.clear();
        check(length==14?s.size()==14:s.size()<=9,"path length");
        for(int i=0;i<int(s.size());i++){
            int m=hexDigit(s[i]);
            check(!i||allowTurn[hexDigit(s[i-1])][m],"normal");
        }
    }
    return a;
}
static U bin(const State& y,const Names& rp){
    U v=0;
    for(int j:{2,4,5,6})v=8*v+(y[rp[j]]-36);
    return v;
}
static int norm(const State& y,const Names& rp){
    int f=normalize[y[rp[0]]][y[rp[1]]];
    check(f<12,"labels outside orbit");return f;
}
struct Count {
    Hist hist;
    L rows=0,bodies=0;
    void add(U n,L k=1){if(k){hist[n]+=k;bodies+=k;rows+=k*n;}}
};
struct Task {vector<Row>* maps;Row end;};
struct Plan {
    map<Names,vector<Row>> groups;
    map<U,vector<Task>> bins;
    Names root,mid;
    L setups=0,finishes=0,products=0;
    map<U,L> suffixMultiplicity;
    Plan(const Input& q,const vector<string>& a,const vector<string>& b){
        root=reps(q.root);mid=reps(q.mid);
        auto shape=canonical(centres(q.root)),endpoint=canonical(centres(q.mid));
        for(auto& p:a){
            State t=back(id,p),z;
            for(int j=36;j<60;j++)z[j]=q.mid[t[j]];
            check(canonical(centres(z))==shape,"setup shape");
            Row r;
            for(int j=0;j<36;j++)r[j]=t[(j+24)%36];
            Names names;
            for(int j=0;j<8;j++)names[j]=z[root[j]];
            groups[names].push_back(r);
        }
        for(auto& [k,v]:groups){
            sort(v.begin(),v.end());v.erase(unique(v.begin(),v.end()),v.end());setups+=v.size();
        }
        set<State> suffix;
        for(auto& p:b){
            auto y=back(solved,p);
            check(canonical(centres(y))==endpoint,"finish shape");
            int f=norm(y,mid);for(auto& i:y)i=label[f][i];
            suffix.insert(y);
        }
        finishes=suffix.size();products=setups*finishes;
        map<Row,U> suffixByBody;
        for(auto& y:suffix){
            Row body;copy_n(y.begin()+24,36,body.begin());suffixByBody[body]++;
            B which[44]{};
            for(int k=0;k<8;k++)which[sites[k]]=y[mid[k]];
            for(auto& [k,v]:groups){
                State z{};
                for(int j=0;j<8;j++)z[root[j]]=which[k[j]];
                int f=norm(z,root);for(int j=0;j<8;j++)z[root[j]]=label[f][z[root[j]]];
                Row t;
                for(int j=0;j<36;j++)t[j]=label[f][y[j]];
                bins[bin(z,root)].push_back({&v,t});
            }
        }
        for(auto& [key,n]:suffixByBody)suffixMultiplicity[n]+=12;
        check(bins.size()<=48,"too many palette bins");
    }
};
struct Bound{L limit,cap,excess,maxSetups,maxFinishes;};
static Bound capacity(const Plan& plan){
    // For a fixed target body, each distinct suffix body determines at
    // most one inverse setup action on edges and the eight classes.
    // Conversely a setup action determines a unique suffix body.
    map<U,L> mult;
    for(auto& [k,v]:plan.groups){
        for(size_t i=0;i<v.size();){
            size_t j=i+1;while(j<v.size()&&!memcmp(v[i].data(),v[j].data(),12))j++;
            mult[j-i]++;i=j;
        }
    }
    L ma=mult.rbegin()->first,mb=plan.suffixMultiplicity.rbegin()->first;
    Bound best{~L(0),0,0,ma,mb};
    for(L c=0;c<=ma;c++){
        L excess=0;
        for(auto [m,n]:mult)if(m>c)excess+=(m-c)*n;
        L value=c*12*plan.finishes+excess*mb;
        if(value<best.limit)best={value,c,excess,ma,mb};
    }
    return best;
}
using Selection=array<set<Key>,2>;
static Selection selectRows(Plan& p,L& matched){
    Selection sel;matched=0;
    // A forward setup takes the requested corner to a particular middle
    // corner. Only finishes with that exact corner in the right frame fit.
    for(int c=0;c<2;c++){
        Lane need=wanted(c);
        map<vector<Row>*,vector<pair<Lane,U>>> index;
        for(auto& [palette,v]:p.groups){
            auto& list=index[&v];list.reserve(v.size());
            for(U i=0;i<v.size();i++){
                Lane mid;
                for(int j=0;j<24;j++)mid[v[i][12+j]]=need[j];
                list.emplace_back(mid,i);
            }
            sort(list.begin(),list.end());
        }
        for(auto& [k,tasks]:p.bins)for(auto& t:tasks){
            auto& list=index.at(t.maps);
            Lane x;copy_n(t.end.begin(),24,x.begin());
            for(auto it=lower_bound(list.begin(),list.end(),make_pair(x,U(0)));
                it!=list.end()&&it->first==x;it++){
                auto& a=t.maps->at(it->second);
                Row r{};for(int j=0;j<12;j++)r[j]=t.end[a[j]];
                sel[c].insert(entry(k,r));matched++;
            }
        }
    }
    return sel;
}
template<class T> static void tally(vector<T>& rows,int width,Count& result){
    sort(rows.begin(),rows.end());
    U n=0;
    for(size_t i=0;i<rows.size();i++){
        if(i&&rows[i]==rows[i-1])continue;
        if(i&&memcmp(rows[i].data(),rows[i-1].data(),width)){
            result.add(n);n=0;
        }
        n++;
    }
    if(n)result.add(n);
}
static U token(const Row& r,const Row& q,int bits){
    L v=0;
    for(int i=0;i<10;i++)v=(v<<4)|(q[r[i]]-24);
    return (v*0x9e3779b97f4a7c15ULL)>>(64-bits);
}
static Count sparse(const Plan& p,int bits,L& expanded){
    vector<L> seen(1u<<(bits-6)),twice(seen.size());
    Count result;vector<Row> collisions;expanded=0;
    for(auto& [name,tasks]:p.bins){
        fill(seen.begin(),seen.end(),0);
        fill(twice.begin(),twice.end(),0);
        L n=0;
        for(auto& t:tasks){
            n+=t.maps->size();
            for(auto& a:*t.maps){
                U h=token(a,t.end,bits);L m=1ULL<<(h&63);U j=h>>6;
                twice[j]|=seen[j]&m;
                seen[j]|=m;
            }
        }
        collisions.clear();
        for(auto& t:tasks)for(auto& a:*t.maps){
            U h=token(a,t.end,bits);
            if(!(twice[h>>6]&(1ULL<<(h&63))))continue;
            Row x;
            for(int j=0;j<36;j++)x[j]=t.end[a[j]];
            collisions.push_back(x);
        }
        expanded+=collisions.size();
        result.add(1,n-collisions.size());
        tally(collisions,12,result);
    }
    return result;
}
// Reference expands every original pair including duplicate actions. Keep
// full named states and sort each by all 36 body sites, then all 24 corners.
static Count direct(const Input& q,const vector<string>& a,const vector<string>& b,Selection& control){
    auto rp=reps(q.root);
    vector<State> starts;
    for(auto& w:b)starts.push_back(back(solved,w));
    vector<State> all;all.reserve(a.size()*b.size());
    Lane wantedRows[]={wanted(0),wanted(1)};
    for(auto& p:a){
        auto t=back(id,p);
        for(auto& y:starts){
            State x;
            int f=normalize[y[t[rp[0]]]][y[t[rp[1]]]];
            check(f<12,"reference frame");
            for(int j=0;j<60;j++)x[j]=label[f][y[t[(j+24)%60]]];
            for(int c=0;c<2;c++)if(!memcmp(x.data()+36,wantedRows[c].data(),24)){
                State full;copy_n(x.begin(),36,full.begin()+24);
                Row r{};copy_n(x.begin(),12,r.begin());
                control[c].insert(entry(bin(full,rp),r));
            }
            all.push_back(x);
        }
    }
    Count r;tally(all,36,r);return r;
}
#ifndef WAVE_STREAM
int main(int argc,char** argv)try{
    check(argc==4,"inputs pairs bits");setup();labels();
    int bits=stoi(argv[3]);check(8<=bits&&bits<=27,"bitmap size");
    auto inputs=names::inputs(argv[1]);
    ifstream file(argv[2]);
    for(U i=0;i<inputs.size();i++){
        U j,n,m;check(bool(file>>j>>n>>m)&&j==i&&n&&m,"query");
        auto a=readList(file,n,14),b=readList(file,m,9);
        auto t=Clock::now();
        Plan plan(inputs[i],a,b);
        double build=ms(t);L expanded;
        t=Clock::now();auto r=sparse(plan,bits,expanded);double elapsed=ms(t);
        t=Clock::now();auto bound=capacity(plan);double boundTime=ms(t);
        L matched=0;
        t=Clock::now();auto sel=selectRows(plan,matched);
        L both=0;for(auto& key:sel[0])both+=sel[1].count(key);
        double selection=ms(t);
        Selection control;
        t=Clock::now();auto full=direct(inputs[i],a,b,control);double baseline=ms(t);
        check(control==sel&&full.hist.rbegin()->first<=bound.limit,"probe or ceiling");
        check(r.hist==full.hist,"distinct histogram mismatch");
        cout<<"row "<<i<<" prefixes "<<n<<" tails "<<m<<" paths "<<L(n)*m<<" actions "
            <<plan.setups<<" finishes "<<plan.finishes<<" products "<<plan.products
            <<" groups "<<plan.groups.size()<<" bins "<<plan.bins.size()<<" expanded "<<expanded
            <<" states "<<r.rows<<" bodies "<<r.bodies<<" build_ms "<<build<<" sparse_ms "<<elapsed
            <<" direct_ms "<<baseline<<" cap "<<bound.cap<<" excess "<<bound.excess
            <<" maxA "<<bound.maxSetups<<" maxB "<<bound.maxFinishes<<" bound "<<bound.limit
            <<" capacity_ms "<<boundTime<<" matched "<<matched<<" first "<<sel[0].size()
            <<" second "<<sel[1].size()<<" both "<<both<<" lane_ms "<<selection<<" hist";
        for(auto [k,count]:r.hist)cout<<" "<<k<<":"<<count;
        cout<<endl;
    }
    string data;check(!(file>>data),"extra data");return 0;
}catch(exception& ex){cerr<<ex.what()<<endl;return 1;}
#endif
