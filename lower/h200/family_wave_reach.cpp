// Whole-body positive propagation. The graph is intentionally incomplete.
// No failure in this program is evidence for a lower bound.
#define FTO_TRACE_ONLY
#include "global_inverse.cpp"
#include <chrono>
#include <sstream>
#include <numeric>
using Clock=chrono::steady_clock;
static auto tick=Clock::now();
static double elapsed(){auto t=Clock::now();double s=chrono::duration<double>(t-tick).count();tick=t;return s;}
namespace reach {
constexpr B miss=24;
struct Arc {int to=-1; U g=0;};
struct Node {
    Body key;
    vector<U> stab;
    array<Arc,16> edge;
    Mask cost;
    unsigned layer;
    explicit Node(Body b,unsigned k):key(b),stab(stabilizer(b)),layer(k){cost.fill(miss);}
};
static vector<Node> nodes;
static map<Body,int> ids;
static B turn[G][16],back[G][16];
static Indices inv[G];
static U mult[G][G];
static U reverseG[G];
static vector<Body> input;
static vector<Arc> roots;
static Arc lookup(const Body& b,int layer=-1){
    auto [k,g]=canon(b);
    auto it=ids.find(k);
    if(it!=ids.end())return {it->second,g};
    if(layer<0)return {};
    int n=nodes.size();
    ids.emplace(k,n);
    nodes.emplace_back(k,layer);
    return {n,g};
}
static void groupTables(){
    map<pair<Row,Row>,U> index;
    for(U g=0;g<G;g++)check(index.emplace(make_pair(group[g].p,group[g].c),g).second,"action");
    for(U g=0;g<G;g++){
        auto& p=group[g].p;
        for(U i=0;i<N;i++)inv[g][act[g][i]]=i;
        for(B m=0;m<16;m++){
            int found=0;
            for(B a=0;a<16;a++){
                int i=0;
                while(i<60&&moves[m][p[i]]==p[moves[a][i]])++i;
                if(i==60){turn[g][m]=a;back[g][a]=m;++found;}
            }
            check(found==1,"move transport");
        }
        for(U h=0;h<G;h++){
            Row a,b;
            for(int i=0;i<60;i++){
                a[i]=p[group[h].p[i]];
                b[i]=group[h].c[group[g].c[i]];
            }
            mult[g][h]=index.at({a,b});
            if(!mult[g][h])reverseG[g]=h;
        }
        check(mult[g][reverseG[g]]==0,"inverse symmetry");
    }
}
static void graph(unsigned count,int radius,const char* extra){
    ifstream in("bodies");
    string s;
    for(unsigned n=0;n<count;n++){
        check(bool(in>>s),"bodies");
        input.push_back(readhex<36>(s));
        auto r=lookup(input.back(),0);
        check(r.to==int(n),"duplicate body");
        roots.push_back(r);
    }
    for(int l=1;l<=radius;l++){
        size_t end=nodes.size();
        for(size_t j=0;j<end;j++)if(nodes[j].layer==unsigned(l-1)){
            Body b=nodes[j].key;
            for(B m=0;m<16;m++)lookup(moved(b,m),l);
        }
        cerr<<"radius "<<l<<" bodies "<<nodes.size()<<endl;
    }
    if(string(extra)!="-"){
        ifstream f(extra);check(bool(f),"extra bodies");
        string line;
        while(getline(f,line)){
            istringstream row(line);check(bool(row>>s),"extra key");
            lookup(readhex<36>(s),radius+1);
        }
    }
    size_t edges=0;
    for(auto& n:nodes)for(B m=0;m<16;m++){
        Arc a=lookup(moved(n.key,m));
        n.edge[m]=a;
        if(a.to<0)continue;
        ++edges;
        check(transformRow(moved(n.key,m),a.g)==nodes[a.to].key,"arc");
    }
    cerr<<"graph "<<nodes.size()<<" arcs "<<edges<<" seconds "<<elapsed()<<endl;
}
static bool advance(Arc& p,B m){
    auto q=nodes[p.to].edge[turn[p.g][m]];
    if(q.to<0)return false;
    p={q.to,mult[p.g][q.g]};
    return true;
}
static void store(Arc p,U i,B cost){
    auto& d=nodes[p.to].cost[act[p.g][i]];
    d=min(d,cost);
}
static void close(Node& n){
    for(auto g:n.stab)if(g)for(U i=0;i<N;i++){
        auto& d=n.cost[act[g][i]];
        d=min(d,n.cost[i]);
    }
}
static void row(Arc a,U i,const B* w,B len,unsigned strip){
    store(a,i,len);
    for(B j=0;j<len && j<strip;j++){
        B m=w[j];
        if(j+1<len && m%8!=w[j+1]%8 && commutes[m][w[j+1]]){
            Arc other=a;
            if(advance(other,w[j+1]))
                store(other,turns[w[j+1]][i],len-j-1);
        }
        if(!advance(a,m))break;
        i=turns[m][i];
        store(a,i,len-j-1);
    }
}
static void decode(const string& s,B* w,B& n){
    check(s=="-"||(!s.empty()&&s.size()<=23),"path length");
    n=s=="-"?0:B(s.size());
    for(B j=0;j<n;j++){
        char c=s[j];
        check((c>='0'&&c<='9')||(c>='a'&&c<='f'),"turn");
        w[j]=c>='a'?10+c-'a':c-'0';
    }
}
static void seeds(unsigned strip){
    ifstream f("complete.txt");
    string tag,raw,s;
    for(size_t k=0;k<roots.size();k++){
        check(bool(f>>tag>>raw)&&tag=="FTO1"&&readhex<36>(raw)==input[k],"header");
        for(U i=0;i<N;i++){
            check(bool(f>>s),"short source");
            B w[23],len;decode(s,w,len);
            Body b=input[k];U j=i;
            for(B l=0;l<len;l++){
                b=moved(b,w[l]);j=turns[w[l]][j];
            }
            bool ok=false;
            for(auto& g:frames)if(equal(b.begin(),b.end(),g.begin()+24)
                      &&equal(corners[j].begin(),corners[j].end(),g.begin())){ok=true;break;}
            check(ok,"bad source solution");
            row(roots[k],i,w,len,strip);
        }
    }
    if(roots.size()==1448)check(!(f>>tag),"trailing source");
    for(auto& n:nodes)close(n);
    cerr<<"seeds "<<roots.size()*N<<" seconds "<<elapsed()<<endl;
}
static string hex(const Body& b){
    string s;for(B x:b){s+="0123456789abcdef"[x/16];s+="0123456789abcdef"[x%16];}
    return s;
}
static void summary(const string& name){
    L positions=0,bodies=0,fullCount=0,holes=0,nearby=0;
    ofstream out(name+".tsv");
    ofstream near(name+"-near.tsv");
    for(auto& n:nodes){
        unsigned k=count_if(n.cost.begin(),n.cost.end(),[](B c){return c<miss;});
        positions+=L(k)*(48/n.stab.size());bodies+=bool(k);fullCount+=k==N;
        holes+=N-k;nearby+=k>=N-128;
        B worst=*max_element(n.cost.begin(),n.cost.end());
        out<<hex(n.key)<<'\t'<<n.layer<<'\t'<<n.stab.size()<<'\t'<<N-k<<'\t'
           <<int(worst);
        if(worst<=22)out<<'\t'<<count_if(n.cost.begin(),n.cost.end(),[](B x){return x>21;});
        out<<'\n';
        if(worst==22){
            near<<hex(n.key)<<'\t'<<n.stab.size();
            for(U i=0;i<N;i++)if(n.cost[i]>21){
                bool minimum=true;
                for(U g:n.stab){
                    check(n.cost[act[g][i]]==n.cost[i],"stabilizer cost");
                    if(act[g][i]<i)minimum=false;
                }
                if(minimum)near<<'\t'<<i;
            }
            near<<'\n';
        }
    }
    check(bool(out)&&bool(near),"summary");
    cout<<name<<" "<<bodies<<" "<<fullCount<<" "<<positions<<" "<<holes<<" "<<nearby<<endl;
}
static void solve(){
    // At budget d the source set is frozen at d-1. If any move reaches
    // a solved neighbour, pulling back that solution certifies the row.
    L work=0;
    for(B d=1;d<miss;d++){
        for(auto& n:nodes){
            for(B m=0;m<16;m++){
                auto [t,g]=n.edge[m];
                if(t<0)continue;
                const auto& c=nodes[t].cost;
                for(U i=0;i<N;i++)if(n.cost[i]>d){
                    ++work;
                    if(c[act[g][turns[m][i]]]<d)n.cost[i]=d;
                }
            }
        }
    }
    cerr<<"scalar "<<work<<" seconds "<<elapsed()<<endl;
}
#include "family_wave_masks.hpp"
#include "family_wave_extract.hpp"
// Scalar frontier baseline. Bucket once per distance. Cache each inverse
// corner permutation and skip entries superseded by shorter routes.
static void sparse(){
    struct EdgeLink {int dest; const Indices* map;};
    vector<vector<EdgeLink>> adj(nodes.size());
    map<int,Indices> perms;
    using Layer=vector<vector<U>>;
    array<Layer,miss> layer;
    for(auto& a:layer)a.resize(nodes.size());
    for(unsigned i=0;i<nodes.size();i++){
        auto& n=nodes[i];
        for(B m=0;m<16;m++){
            auto [t,g]=n.edge[m];
            if(t<0)continue;
            auto [it,fresh]=perms.try_emplace(16*g+m);
            if(fresh)for(U k=0;k<N;k++)it->second[k]=turns[m^8][inv[g][k]];
            adj[t].push_back({int(i),&it->second});
        }
        for(U j=0;j<N;j++)if(n.cost[j]<23)layer[n.cost[j]][i].push_back(j);
    }
    cerr<<"sparse_setup "<<elapsed()<<endl;
    L moved=0;
    for(B d=0;d<23;d++){
        for(unsigned i=0;i<nodes.size();i++){
            auto& front=layer[d][i];
            if(front.empty())continue;
            auto& a=nodes[i].cost;
            front.erase(remove_if(front.begin(),front.end(),[&](U j){return a[j]!=d;}),front.end());
            for(auto [t,op]:adj[i]){
                auto& b=nodes[t].cost;
                auto& next=layer[d+1][t];
                moved+=front.size();
                for(U j:front){
                    U k=(*op)[j];
                    if(b[k]>d+1){
                        b[k]=d+1;
                        if(d+1<23)next.push_back(k);
                    }
                }
            }
        }
        Layer().swap(layer[d]);
    }
    cerr<<"sparse "<<moved<<" seconds "<<elapsed()<<endl;
}
static void race(){
    vector<Mask> before,expected;
    before.reserve(nodes.size());
    for(auto& n:nodes)before.push_back(n.cost);
    elapsed();sparse();expected.reserve(nodes.size());
    for(size_t i=0;i<nodes.size();i++){
        expected.push_back(nodes[i].cost);
        nodes[i].cost=before[i];
    }
    vector<Mask>().swap(before);
    elapsed();packed(false);
    for(size_t i=0;i<nodes.size();i++)check(expected[i]==nodes[i].cost,"distance mismatch");
    cerr<<"levels_equal "<<nodes.size()*N<<" seconds "<<elapsed()<<endl;
}
}
int main(int argc,char** argv)try{
    using namespace reach;
    if(argc==3){model();groupTables();compact(argv[1],argv[2]);return 0;}
    check(argc==6||argc==7,"families radius strip extra compare|packed|scalar|sparse|race [baseline]");
    int count=stoi(argv[1]),radius=stoi(argv[2]),strip=stoi(argv[3]);
    check(count>0&&count<=1448&&radius>=0&&radius<=2&&strip>=0&&strip<=23,"parameters");
    model();groupTables();
    graph(count,radius,argv[4]);seeds(strip);summary("seed");elapsed();
    string mode=argv[5];
    check(mode=="compare"||mode=="packed"||mode=="scalar"||mode=="sparse"||mode=="race","mode");
    if(mode=="scalar")solve();else if(mode=="sparse")sparse();
    else if(mode=="race")race();else packed(mode=="compare");
    summary("fixed");
    if(argc==7){elapsed();exportNew(argv[6],strip);}
    return 0;
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
