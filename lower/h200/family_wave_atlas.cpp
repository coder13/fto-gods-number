// One H-coordinate table for every source. Group both face classes by
// conjugating one of them, then retain every lift of each centre colouring.
#define FAMILY_WAVE_LIBRARY
#include "family_wave_ball.cpp"
#include <fstream>
#include <unordered_map>
#include <sstream>
#include <cstring>

namespace atlas {
constexpr int G=576;
struct Action{P p,c;};
struct MoveList{B len,move[23];};
using Body=array<B,36>;
using Index=uint16_t;
struct Reference{int source,g,h;};
struct Cell{P base;vector<Reference> refs;int stabilizer;};
struct Class{E representative;vector<int> lifts;};
struct Root{P b;int key[2];};
vector<Root> roots;
vector<Cell> cells;
C rows[K];
Action action[G];
int side[G],twist[G][16];
unordered_map<U,Class> classes;
int triInv[81];
P body(P x){copy_n(id.begin(),24,x.begin());return x;}
P image(P x,int g){return body(prod(action[g].c,prod(x,action[g].p)));}
P at(const P& x,int h){return prod(prod(x,H[0].core[h/81]),H[0].trits[h%81]);}
string text(const P& x){
    string s;
    for(int j=24;j<60;j++){
        s+="0123456789abcdef"[x[j]/16];s+="0123456789abcdef"[x[j]%16];
    }
    return s;
}
P parseBody(string s){
    ck(s.size()==72,"body length");
    P x=id;
    for(int i=0;i<36;i++){
        int a=0;
        for(char c:{s[2*i],s[2*i+1]}){
            ck(('0'<=c&&c<='9')||('a'<=c&&c<='f'),"hex");
            a=16*a+(c<='9'?c-'0':10+c-'a');
        }
        ck(a<60,"body digit");x[i+24]=a;
    }
    ck(text(x)==s,"body parse");return x;
}
U code(const E& e){
    U k=0;
    for(auto x:e){
        ck(x==39||x==40||x==42||x==43,"centre alphabet");
        k=(k<<2)|(x==39?0:x==40?1:x==42?2:3);
    }
    return k;
}
E palette(const P& x){
    E e;for(int i=0;i<12;i++)e[i]=x[Bset[i]];
    return e;
}
void init(){
    setup();metric[0].init(0);
    cin.read((char*)rows,sizeof rows);
    cin.read((char*)action,sizeof action);
    ck(bool(cin)&&cin.peek()==EOF,"model width");
    int swaps=0;
    for(int g=0;g<G;g++){
        auto p=action[g].p;
        ck(prod(inv(p),p)==id&&prod(inv(action[g].c),action[g].c)==id,"symmetry");
        for(int a=0;a<16;a++){
            P y=prod(inv(p),prod(mv[a],p));
            int j=find(mv,mv+16,y)-mv;ck(j<16,"move conjugation");
            twist[g][a]=j;
            int flip=(metric[0].alphabet[a]<0)!=(metric[0].alphabet[j]<0);
            if(!a)side[g]=flip;
            ck(side[g]==flip,"class exchange");
        }
        swaps+=side[g];
    }
    ck(swaps==288,"face classes");
    for(int j=0;j<81;j++){
        auto& t=H[0].trits;
        triInv[j]=find(t.begin(),t.end(),inv(t[j]))-t.begin();
        ck(triInv[j]<81,"inverse trits");
    }
    E e=palette(sol);sort(e.begin(),e.end());
    map<int,int> histogram;
    do{
        if(classes.count(code(e)))continue;
        P x=sol;
        for(int j=0;j<12;j++)x[Bset[j]]=e[j];
        for(int i=0;i<K;i++){
            E y=palette(prod(x,H[0].core[i]));
            auto& c=classes[code(y)];
            if(c.lifts.empty())c.representative=e;
            ck(c.representative==e&&y>=e,"colour orbit");
            c.lifts.push_back(i);
        }
        histogram[classes.at(code(e)).lifts.size()]++;
    }while(next_permutation(e.begin(),e.end()));
    ck(classes.size()==369600,"colour coverage");
    cout<<"centre_stabilizer_orbits";
    for(auto [s,n]:histogram)cout<<" "<<s<<":"<<n;
    cout<<endl;
}
// The four edge cycles are disjoint. Choose the smallest edge at the
// earliest position of each cycle independently. This fixes all trits.
P normalize(const P& x,int& digit,const Class*& core){
    int j=0;
    for(int f:{1,3,9,27}){
        auto& t=H[0].trits;
        int i=24;while(i<36&&t[f][i]==i)++i;
        ck(i<36,"trit support");
        int a=x[i],b=x[t[f][i]],c=x[t[2*f][i]];
        j+=a<b&&a<c?0:b<c?f:2*f;
    }
    P root=prod(x,H[0].trits[j]);
    core=&classes.at(code(palette(root)));
    for(int k=0;k<12;k++)root[Bset[k]]=core->representative[k];
    digit=triInv[j];
    return root;
}
void partition(){
    map<P,int> ids;
    for(int n=0;n<int(roots.size());n++){
        auto& r=roots[n];P low[2];low[0].fill(255);low[1].fill(255);
        struct Ref{int g,j;const Class* cls;};
        vector<Ref> best[2];
        for(int g=0;g<G;g++){
            int j,s=side[g];const Class* cls;
            P b=normalize(image(r.b,g),j,cls);
            if(b<low[s]){best[s].clear();low[s]=b;}
            if(b==low[s])best[s].push_back({g,j,cls});
        }
        for(int s:{0,1}){
            auto [it,added]=ids.emplace(low[s],cells.size());
            if(added)cells.push_back({low[s],{},int(best[s].front().cls->lifts.size())});
            auto& c=cells[r.key[s]=it->second];
            for(auto a:best[s]){
                ck(int(a.cls->lifts.size())==c.stabilizer,"stabilizer size");
                for(int i:a.cls->lifts){
                    int h=i*81+a.j;
                    ck(body(at(c.base,h))==image(r.b,a.g),"anchor lifting");
                    c.refs.push_back({n,a.g,h});
                }
            }
        }
    }
    map<int,int> stabs,counts;
    L lifts=0,bodies=0;
    for(auto& c:cells){
        stabs[c.stabilizer]++;counts[c.refs.size()]++;
        lifts+=c.refs.size();bodies+=N/c.stabilizer;
    }
    cout<<"roots "<<roots.size()<<" blocks "<<cells.size()<<" lifts "<<lifts<<" bodies_before_symmetry "<<bodies<<endl;
    cout<<"stabilizers";for(auto [s,n]:stabs)cout<<" "<<s<<":"<<n;
    cout<<"\nref_counts";for(auto [s,n]:counts)cout<<" "<<s<<":"<<n;
    cout<<endl;
}
struct Rows{
    vector<MoveList> data;
    unsigned at[32768]{};
    int hash(const C& c)const{
        L v=0;
        for(int i=0;i<24;i+=4)v=(v<<6)+(c[i]<<3)+c[i+1];
        return (v*0x9e3779b97f4a7c15ULL)>>49;
    }
    int rank(const C& x)const{
        int i=hash(x);
        while(at[i]&&rows[at[i]-1]!=x)i=(i+1)&32767;
        ck(at[i]!=0,"unrankable corner");
        return at[i]-1;
    }
    void load(const char* path){
        for(int i=0;i<K;i++){
            int j=hash(rows[i]);while(at[j])j=(j+1)&32767;
            at[j]=i+1;ck(rank(rows[i])==i,"duplicate row");
        }
        ifstream in(path);string tag,raw,s;
        data.resize(K*roots.size());
        for(int k=0;k<int(roots.size());k++){
            ck(bool(in>>tag>>raw)&&tag=="FTO1"&&raw==text(roots[k].b),"ledger header");
            for(int i=0;i<K;i++){
                ck(bool(in>>s)&&s.size()<=23,"ledger width");
                auto& r=data[k*K+i];
                r.len=s=="-"?0:s.size();
                for(int j=0;j<r.len;j++){
                    char c=s[j];
                    ck(('0'<=c&&c<='9')||('a'<=c&&c<='f'),"ledger turn");
                    r.move[j]=(c<='9'?c-'0':c-'a'+10);
                }
            }
        }
        ck(!(in>>s),"ledger tail");
    }
} ledgers;
struct Source{
    int source,g,h;
    C positions;
    P colours;
    explicit Source(Reference r):source(r.source),g(r.g),h(r.h){
        positions=corner(prod(H[0].core[h/81],inv(action[g].p)));
        colours=inv(action[g].c);
    }
    int index(int i)const{
        C c;
        for(int j=0;j<24;j++)c[j]=colours[rows[i][positions[j]]];
        return ledgers.rank(c);
    }
    Ball get(int i)const{
        const auto& w=ledgers.data[source*K+index(i)];
        int a=h,j=0;
        for(;j<w.len;j++){
            int t=metric[0].alphabet[twist[g][w.move[j]]];
            if(t<0)break;
            a=metric[0].step(a,t);
        }
        return {a,min(11,23+j-w.len)};
    }
};
P canonical(P x){
    P y=x;
    for(int g=0;g<G;g++)y=min(y,image(x,g));
    return y;
}
struct Candidate {
    int v;
    int inverse;
    int tag;
};
struct Scan{
    const Metric& m=metric[0];
    vector<int> seen=vector<int>(N),d=vector<int>(N),stamp=vector<int>(N);
    int serial=0, cellId=0;
    L lookups=0,tests=0,initial=0,sampled=0,probed=0;
    int live=0;
    map<P,pair<int,int>> hits;
    vector<vector<int>> prior;
    void exclude(const char* path){
        auto t=Clock::now();
        prior.resize(cells.size());
        map<P,int> index;
        for(int j=0;j<int(cells.size());j++)index.emplace(cells[j].base,j);
        ifstream in(path);string line;L links=0;
        while(getline(in,line)){
            auto key=parseBody(line.substr(0,72));
            for(int g=0;g<G;g++){
                int a;const Class* cls;
                auto base=normalize(image(key,g),a,cls);
                auto j=index.find(base);if(j==index.end())continue;
                for(int i:cls->lifts){
                    prior[j->second].push_back(i*81+a);
                    links++;
                }
            }
        }
        ck(in.eof(),"prior file");
        cout<<"prior_links "<<links<<" map_ms "<<millis(t)<<endl;
    }
    int dist(const Candidate& c,int a){
        if(stamp[a]!=c.tag){
            d[a]=m.path[m.walk(c.inverse,a)].n;stamp[a]=c.tag;
        }
        return d[a];
    }
    bool covered(const Candidate& c,const Lane& lane){
        tests++;
        for(auto b:lane)if(dist(c,b.a)<=b.r)return true;
        return false;
    }
    void run(int j,int count,ofstream& log){
        auto& cell=cells[j];
        ++cellId;
        if(!prior.empty())for(int h:prior[j])seen[h]=cellId;
        vector<Source> src;
        for(auto& r:cell.refs){
            seen[r.h]=cellId;
            src.emplace_back(r);
        }
        vector<pair<L,int>> order;
        vector<Lane> sample(count);
        auto row=[](int k){return (k*7919+137)%K;};
        for(int k=0;k<count;k++){
            L size=0;
            for(auto& s:src){
                auto b=s.get(row(k));
                size+=m.volume[b.r];sample[k].push_back(b);lookups++;
            }
            order.emplace_back(size,k);
        }
        sort(order.begin(),order.end());
        vector<Candidate> candidates;
        auto emit=[&](int v){
            if(seen[v]==cellId)return;
            seen[v]=cellId;
            Candidate c{v,m.inverse(v),++serial};
            initial++;
            for(auto [size,k]:order)if(!covered(c,sample[k]))return;
            candidates.push_back(c);
        };
        const auto [cost,gate]=order.front();
        if(cost>=N){
            for(int v=0;v<N;v++)emit(v);
        }else{
            for(auto b:sample[gate])
                for(int i=0;i<m.volume[b.r];i++)emit(m.walk(b.a,m.bfs[i]));
        }
        sampled+=candidates.size();
        live+=!candidates.empty();
        log<<j<<'\t'<<src.size()<<'\t'<<cell.stabilizer<<'\t'<<cost<<'\t'<<candidates.size();
        // Additional rows are generated only while at least one body survives.
        int reached=count;
        for(;reached<K&&!candidates.empty();reached++){
            int i=row(reached);
            Lane lane;
            for(auto& s:src){lane.push_back(s.get(i));lookups++;}
            candidates.erase(remove_if(candidates.begin(),candidates.end(),
                [&](const Candidate& c){return !covered(c,lane);}),candidates.end());
        }
        for(auto& c:candidates){
            auto key=canonical(body(at(cell.base,c.v)));
            hits.emplace(key,make_pair(j,c.v));
            probed++;
        }
        log<<'\t'<<reached<<'\t'<<candidates.size()<<'\n';
    }
    void all(int count,const string& name){
        ck(gcd(7919,K)==1&&count>0&&count<=K,"sample size");
        ofstream log(name+".tsv"),out(name+"-hits.tsv");
        auto t=Clock::now();
        for(int j=0;j<int(cells.size());j++){
            run(j,count,log);
            if(j%100==99)cerr<<"cells "<<j+1<<" lifted "<<initial<<" sample "<<sampled<<" hits "<<hits.size()<<" ms "<<millis(t)<<endl;
        }
        for(auto& [key,p]:hits)out<<text(key)<<'\t'<<p.first<<'\t'<<p.second<<'\n';
        log.close();out.close();ck(bool(log)&&bool(out),"report");
        cout<<"sample "<<count<<" initial "<<initial<<" survived "<<sampled<<" active "<<live
            <<" queries "<<lookups<<" tests "<<tests<<" passed "<<probed<<" canonical "<<hits.size()
            <<" ms "<<millis(t)<<endl;
    }
};
}
#ifndef FAMILY_ATLAS_LIBRARY
int main(int argc,char** argv)try{
    using namespace atlas;
    ios::sync_with_stdio(false);cin.tie(nullptr);
    ck(argc==2||argc==5||argc==6,"bodies [complete.txt sample output [prior]]");
    auto t=Clock::now();init();cout<<"setup_ms "<<millis(t)<<endl;
    ifstream in(argv[1]);string s;
    while(in>>s)roots.push_back({parseBody(s),{}});
    ck(in.eof()&&roots.size(),"bodies");
    t=Clock::now();partition();cout<<"partition_ms "<<millis(t)<<endl;
    if(argc>=5){
        t=Clock::now();ledgers.load(argv[2]);cout<<"load_ms "<<millis(t)<<endl;
        Scan scan;
        if(argc==6)scan.exclude(argv[5]);
        scan.all(stoi(argv[3]),argv[4]);
    }
    return 0;
}catch(exception& ex){cerr<<ex.what()<<endl;return 1;}
#endif
