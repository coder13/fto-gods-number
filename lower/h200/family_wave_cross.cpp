// Join blocks of opposite colours through the edge permutation and
// the two centre-colour orbit types. Each matching pair fixes one body.
#define FAMILY_ATLAS_LIBRARY
#include "family_wave_atlas.cpp"
using namespace atlas;
namespace cross {
struct Half {int cell,trit;};
struct Match {int first,v,second,w,g;};
int swapAction,back[G];
U type(const P& x){return code(classes.at(code(palette(x))).representative);}
U typeA(const P& x){return type(image(x,swapAction));}
L edgeKey(const P& x){
    L v=0;for(int i=24;i<36;i++)v=(v<<4)+(x[i]-24);
    return v;
}
struct Bucket{
    U ca,cb;
    vector<Half> half;
};
unordered_map<L,vector<Bucket>> lookup;
void build(){
    for(int g=0;g<G;g++)if(side[g]){
        swapAction=g;
        auto p=inv(action[g].p),c=inv(action[g].c);
        int j=0;
        while(j<G&&(p!=action[j].p||c!=action[j].c))j++;
        ck(j<G&&side[j],"swap inverse");back[g]=j;
    }
    for(int j=0;j<int(cells.size());j++){
        auto& cell=cells[j];
        for(int t=0;t<81;t++){
            P x=at(cell.base,t);
            U a=typeA(x),b=type(x);
            auto& list=lookup[edgeKey(x)];
            size_t i=0;while(i<list.size()&&(list[i].ca!=a||list[i].cb!=b))++i;
            if(i==list.size())list.push_back({a,b,{}});
            list[i].half.push_back({j,t});
        }
    }
    L half=0;
    for(auto& e:lookup)half+=e.second.size();
    cout<<"edge_keys "<<lookup.size()<<" join_keys "<<half<<endl;
}
template<class Visitor> void pairBlocks(Visitor visit){
    L total=0,relevant=0,matched=0,pairs=0;
    for(int k=0;k<int(cells.size());k++)for(int t=0;t<81;t++){
        auto y=at(cells[k].base,t);
        for(int g=0;g<G;g++)if(side[g]){
            total++;
            P r=image(y,g);
            auto ei=lookup.find(edgeKey(r));
            if(ei==lookup.end())continue;
            ++relevant;
            U a=typeA(r),b=type(r);
            for(auto& bucket:ei->second)if(bucket.ca==a&&bucket.cb==b){
                ++matched;
                for(auto left:bucket.half){
                    pairs++;
                    visit(left.cell,left.trit,k,t,g,r);
                }
            }
        }
    }
    cout<<"half_visits "<<total<<" edge_matches "<<relevant<<" type_matches "<<matched<<" pairs "<<pairs<<endl;
}
struct Found{P raw;Match m;};
struct Join{
    map<P,Found> all;
    set<P> known;
    L duplicates=0;
    void add(int j,int a,int k,int b,int g,P x){
        auto left=at(cells[j].base,a);
        for(int p:A)x[p]=left[p];
        int v=classes.at(code(palette(x))).lifts.front()*81+a;
        int w=classes.at(code(palette(image(x,back[g])))).lifts.front()*81+b;
        ck(body(at(cells[j].base,v))==x&&image(at(cells[k].base,w),g)==x,"pair mismatch");
        auto key=canonical(x);
        auto [it,fresh]=all.emplace(key,Found{x,{j,v,k,w,g}});
        if(!fresh){
            auto m=it->second.m;
            ck(minmax(m.first,m.second)==minmax(j,k),"ambiguous block pair");
            duplicates++;
        }
    }
    void read(const char* file){
        ifstream in(file);string line,hex;
        while(getline(in,line)){
            istringstream f(line);ck(bool(f>>hex),"known row");
            P x=parseBody(hex);ck(canonical(x)==x,"canonical key");
            known.insert(x);
        }
        ck(in.eof(),"prior file");
    }
};
struct Side{
    int g,v,base;
    P pos,col;
    vector<Source> src;
    Side(int cell,int h,int sym):g(sym),v(h),base(metric[0].inverse(h)){
        pos=inv(prod(H[0].core[h/81],action[sym].p));
        col=inv(action[sym].c);
        for(auto& ref:cells[cell].refs)src.emplace_back(ref);
    }
    bool solve(int i,string& out)const{
        C c;
        for(int j=0;j<24;j++)c[j]=col[rows[i][pos[j]]];
        auto idx=ledgers.rank(c);
        auto& metricA=metric[0];
        for(auto& s:src){
            Ball b=s.get(idx);
            int delta=metricA.walk(base,b.a);
            auto& path=metricA.path[delta];
            if(path.n>b.r)continue;
            auto& w=ledgers.data[s.source*K+s.index(idx)];
            auto append=[&](int m){out+="0123456789abcdef"[twist[g][m]];};
            for(int j=0;j<path.n;j++){
                auto d=path.steps[j];append(F[0][d%4]+8*(d/4));
            }
            int j=0;
            while(j<w.len&&metricA.alphabet[twist[s.g][w.move[j]]]>=0)++j;
            while(j<w.len)append(twist[s.g][w.move[j++]]);
            ck(out.size()<=23,"cost");
            return true;
        }
        return false;
    }
};
void test(const Join& join,const string& dest){
    ofstream index(dest+".tsv");
    int novel=0,complete=0,left=0,right=0;
    L tested=0;
    for(auto& [key,hit]:join.all){
        if(join.known.count(key))continue;
        ++novel;
        auto m=hit.m;
        Side a(m.first,m.v,0),b(m.second,m.w,m.g);
        vector<string> solutions(K);
        int missing=-1,second=0;
        for(int z=0;z<K;z++){
            int i=(7919*z+137)%K;
            auto& s=solutions[i];
            tested++;
            if(a.solve(i,s))++left;
            else if(b.solve(i,s)){++second;++right;}
            else{missing=i;break;}
            P x=hit.raw;copy_n(rows[i].begin(),24,x.begin());
            for(char c:s)x=prod(x,mv[c<='9'?c-'0':10+c-'a']);
            bool ok=false;for(auto& r:rot)ok|=x==prod(sol,r);
            ck(ok,"solution replay");
        }
        index<<text(key)<<'\t'<<text(hit.raw)<<'\t'<<m.first<<'\t'<<m.second<<'\t'<<missing<<'\t'<<second<<'\n';
        if(missing<0){
            ++complete;
            ofstream f(dest+"-"+text(key)+".txt");
            f<<"FTO1 "<<text(hit.raw)<<"\n";
            for(auto& s:solutions)f<<(s.empty()?"-":s)<<"\n";
            f.close();ck(bool(f),"output ledger");
        }
    }
    index.close();ck(bool(index),"cross index");
    cout<<"outside_prior "<<novel<<" tested "<<tested<<" left "<<left<<" right "<<right<<" completed "<<complete<<endl;
}
}
int main(int argc,char**argv)try{
    ios::sync_with_stdio(false);cin.tie(nullptr);
    ck(argc==2||argc==5,"bodies [complete prior output]");
    init();
    ifstream in(argv[1]);string s;
    while(in>>s)roots.push_back({parseBody(s),{}});
    ck(in.eof()&&roots.size(),"bodies");
    partition();
    auto t=Clock::now();
    cross::build();
    cross::Join join;
    cross::pairBlocks([&](int j,int a,int k,int b,int g,P y){join.add(j,a,k,b,g,y);});
    for(auto& r:roots)ck(join.all.count(canonical(r.b)),"source not in join");
    cout<<"distinct "<<join.all.size()<<" duplicates "<<join.duplicates<<endl;
    cout<<"cross_ms "<<millis(t)<<endl;
    if(argc==5){
        t=Clock::now();join.read(argv[3]);ledgers.load(argv[2]);
        cout<<"load_ms "<<millis(t)<<endl;
        t=Clock::now();cross::test(join,argv[4]);cout<<"replay_ms "<<millis(t)<<endl;
    }
    return 0;
}catch(exception& ex){cerr<<ex.what()<<endl;return 1;}
