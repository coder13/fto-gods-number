// Reconstruct full positive certificates for selected bodies from the input
// ledgers. Only the resulting explicit solutions are trusted after replay.
#define FTO_TRACE_ONLY
#include "global_inverse.cpp"
#include <memory>
#include <set>

using Path=array<B,24>; // byte zero stores length + 1, zero means absent
using Ledger=array<Path,N>;
static map<Body,unique_ptr<Ledger>> wanted;
static set<Body> goals;
static B renameTurn[G][16];

static void setup(){
    for(int g=0;g<G;g++)for(int m=0;m<16;m++){
        const Row& p=group[g].p;
        int matched=0;
        for(int a=0;a<16;a++){
            int i=0;
            while(i<60 && moves[m][p[i]]==p[moves[a][i]])++i;
            if(i==60){renameTurn[g][m]=a;++matched;}
        }
        check(matched==1,"turn transport");
    }
    ifstream in("wanted.txt");
    string text;
    while(in>>text){
        auto k=readhex<36>(text);
        check(canon(k).first==k && goals.insert(k).second,"target order");
        wanted[k];
        for(int m=0;m<16;m++)wanted[canon(moved(k,m)).first];
#ifdef FTO_EXTRA_RING
        for(int m=0;m<16;m++)for(int n=0;n<16;n++)
            wanted[canon(moved(moved(k,m),n)).first];
#endif
    }
    check(!goals.empty(),"empty target list");
}

struct Destination{
    Ledger* rows=nullptr;
    U g=0;
    void offer(U i,const Path& w)const{
        if(!rows||!w[0])return;
        Path& x=(*rows)[act[g][i]];
        if(x[0] && x[0]<=w[0])return;
        x[0]=w[0];
        for(B j=1;j<x[0];j++)x[j]=renameTurn[g][w[j]];
    }
};
static Destination getDest(const Body& b,bool finalOnly=false){
    auto [k,g]=canon(b);
    auto it=wanted.find(k);
    if(it==wanted.end()||(finalOnly&&!goals.count(k)))return {};
    if(!it->second)it->second=make_unique<Ledger>();
    return {it->second.get(),g};
}

static Path parsePath(const string& text){
    Path w{};
    w[0]=1;
    if(text=="-")return w;
    check(text.size()<=23,"length");
    for(char c:text){
        check((c>='0'&&c<='9')||(c>='a'&&c<='f'),"digit");
        w[w[0]++]=c>='a'?10+c-'a':c-'0';
    }
    return w;
}

static Path adjacent(const Path& w,B m){
    Path v{};
    if(!w[0])return v;
    int i=0;
    if(w[0]>1 && w[1]%8==m%8)i=1;
    else if(w[0]>2 && commutes[m^8][w[1]] && w[2]%8==m%8)i=2;
    if(i){
        v[0]=1;
        if(i==2)v[v[0]++]=w[1];
        if(w[i]!=m)v[v[0]++]=m;
        for(int j=i+1;j<w[0];j++)v[v[0]++]=w[j];
    }else if(w[0]<24){
        v[0]=w[0]+1;v[1]=m^8;
        copy(w.begin()+1,w.begin()+w[0],v.begin()+2);
    }
    return v;
}

static void direct(){
    ifstream in("complete.txt");
    string tag,text,s;
    for(int k=0;k<1448;k++){
        check(bool(in>>tag>>text)&&tag=="FTO1","ledger");
        auto b=readhex<36>(text);
        auto here=getDest(b);
        vector<pair<B,Destination>> next;
        for(B m=0;m<16;m++){
            auto d=getDest(moved(b,m));
            if(d.rows)next.emplace_back(m,d);
        }
        for(U i=0;i<N;i++){
            check(bool(in>>s),"missing solution");
            if(!here.rows && next.empty())continue;
            auto w=parsePath(s);
            here.offer(i,w);
            for(auto& [m,d]:next)d.offer(turns[m][i],adjacent(w,m));
        }
    }
    check(!(in>>tag),"extra ledger");
#ifdef FTO_REFRESH
    // Only these supplemental rows, like catalogue rows, also seed
    // one boundary cancellation before the two propagation passes.
    ifstream branch("branch.tsv");
    check(bool(branch),"missing boundary evidence");
    Body previous{};bool ready=false;
    Destination here;
    vector<pair<B,Destination>> adjacentBodies;
    while(branch>>text){
        check(bool(branch>>s),"incomplete boundary evidence");
        Row x=readhex<60>(text);Body b;Corner c;
        copy_n(x.begin(),24,c.begin());copy_n(x.begin()+24,36,b.begin());
        if(!ready||previous!=b){
            ready=true;previous=b;here=getDest(b);adjacentBodies.clear();
            for(B m=0;m<16;m++){
                auto d=getDest(moved(b,m));
                if(d.rows)adjacentBodies.emplace_back(m,d);
            }
        }
        if(!here.rows&&adjacentBodies.empty())continue;
        U i=position.at(c);auto w=parsePath(s);
        here.offer(i,w);
        for(auto& [m,d]:adjacentBodies)d.offer(turns[m][i],adjacent(w,m));
    }
#endif
    for(string name:{"individual.tsv","extra.tsv"}){
        ifstream f(name);
        check(bool(f),"solution file");
        while(f>>text){
            if(text=="END")continue;
            check(bool(f>>s),"missing reply");
            Row x=readhex<60>(text);
            Corner c;copy_n(x.begin(),24,c.begin());
            Body b;copy_n(x.begin()+24,36,b.begin());
            getDest(b).offer(position.at(c),parsePath(s));
        }
    }
}

static void expandTies(){
    for(auto& [k,w]:wanted)if(w){
        for(U g:stabilizer(k))if(g){
            Destination d{w.get(),g};
            for(U i=0;i<N;i++)d.offer(i,(*w)[i]);
        }
    }
}
static void second(bool finalOnly=true){
    // Only use paths directly obtained above. Avoid depending on map order.
    map<Body,unique_ptr<Ledger>> snapshot;
    for(auto& [b,w]:wanted)if(w && (!finalOnly || goals.count(b)))snapshot[b]=make_unique<Ledger>(*w);
    for(auto& [b,w]:wanted)if(w && (finalOnly || snapshot.count(b))){
        const auto& src=snapshot.count(b)?*snapshot.at(b):*w;
        for(B m=0;m<16;m++){
            auto d=getDest(moved(b,m),finalOnly);
            if(d.rows)for(U i=0;i<N;i++)
                d.offer(turns[m][i],adjacent(src[i],m));
        }
    }
}

int main(){
    model();setup();direct();expandTies();
#ifdef FTO_EXTRA_RING
    second(false);expandTies();
#endif
    second();expandTies();
    unsigned count=0;
    for(const Body& b:goals){
        auto& w=wanted.at(b);
        check(bool(w),"absent family");
        string text;
        for(B v:b){
            text+="0123456789abcdef"[v>>4];
            text+="0123456789abcdef"[v&15];
        }
        unsigned missing=count_if(w->begin(),w->end(),[](const Path& p){return p[0]==0;});
        cout<<text<<'\t'<<missing<<'\n';
        if(missing)continue;
        ofstream out(text+".txt");
        out<<"FTO1 "<<text<<'\n';
        for(const auto& p:*w){
            if(p[0]==1)out<<'-';
            for(B j=1;j<p[0];j++)out<<"0123456789abcdef"[p[j]];
            out<<'\n';
        }
        out.close();check(bool(out),"output");++count;
    }
    cerr<<"complete "<<count<<" / "<<goals.size()<<endl;
}
