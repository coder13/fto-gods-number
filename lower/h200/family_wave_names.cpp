// Independent meet in the middle after an unnamed-centre hit.
// Every reverse path has its own entry. A matching edge determines a frame,
// then the entire path determines one corner and one naming.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <limits>
#include <numeric>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
namespace names {
using B=uint8_t;
using U=uint32_t;
using L=uint64_t;
using State=array<B,60>;
using Clock=chrono::steady_clock;
static State solved,turn[16],goal[12];
static B allowTurn[16][16],normal[12][36],frame[12];
static const char* hexes="0123456789abcdef";
static void check(bool cond,const char* what){if(!cond)throw runtime_error(what);}
static int hexDigit(char c){
    if(c>='0'&&c<='9')return c-'0';
    if(c>='a'&&c<='f')return 10+c-'a';
    throw runtime_error("hex");
}
static double ms(Clock::time_point t){
    return chrono::duration<double,milli>(Clock::now()-t).count();
}
static State moveState(const State& x,int m){
    State y;
    for(int i=0;i<60;i++)y[i]=x[turn[m][i]];
    return y;
}
static State parseBody(const string& s){
    check(s.size()==72,"body size");
    State y=solved;
    for(int i=24;i<60;i++)y[i]=16*hexDigit(s[2*i-48])+hexDigit(s[2*i-47]);
    for(int i=24;i<36;i++)check(count(y.begin()+24,y.begin()+36,i)==1,"edge");
    for(int i=36;i<44;i++)check(count(y.begin()+36,y.end(),i)==3,"centres");
    return y;
}
static string raw(const State& x){
    string out;
    for(auto i:x){out.push_back(hexes[i/16]);out.push_back(hexes[i%16]);}
    return out;
}
static void init(){
    cin.read((char*)&solved,60);
    cin.read((char*)turn,sizeof turn);
    cin.read((char*)goal,sizeof goal);
    cin.read((char*)allowTurn,sizeof allowTurn);
    check(bool(cin)&&cin.peek()==EOF&&goal[0]==solved,"model");
    for(int f=0;f<12;f++){
        int j=goal[f][24]-24;check(j>=0&&j<12,"frame");
        frame[j]=f;
        for(int k=24;k<36;k++)normal[j][goal[f][k]]=k-24;
    }
    for(int i=0;i<12;i++){
        check(goal[frame[i]][24]==i+24,"regular action");
        for(int f=0;f<12;f++)for(int j=24;j<36;j++)
            check(normal[goal[f][i+24]-24][goal[f][j]]==normal[i][j],"edge normalization");
        for(int j=36;j<60;j++)for(int k=36;k<60;k++)
            check((goal[i][j]==goal[i][k])==(solved[j]==solved[k]),"palette action");
    }
}
static L key(const State& x){
    auto& labels=normal[x[24]-24];
    L k=0;
    for(int i=25;i<36;i++)k=k*16+labels[x[i]];
    return k;
}
static L pattern(const State& x){
    B labels[44]{};B next=0;
    L out=0;
    for(int i=36;i<60;i++){
        B& n=labels[x[i]];
        if(!n)n=++next;
        // The low two bits alone would collide if the two classes interleave.
        if(i<57)out=8*out+(n-1);
    }
    // Compare this filter only as a necessary test. Full equality follows below.
    return out;
}
static bool same(const State& a,const State& b){
    B tr[44]{};
    for(int i=36;i<60;i++){
        auto& c=tr[a[i]];
        if(c&&c!=b[i])return false;
        c=b[i];
    }
    return true;
}
struct Input{State root,mid;string prefix;int radius,d;};
struct Hit{int row;string suffix;int f;State x;bool boundary;};
struct Reverse{L edge,pattern;U suffix,next;B depth,first,index;};
struct Join{
    static constexpr U NIL=~0U;
    int split;
    vector<U> table;
    vector<Reverse> entries;
    vector<Hit> found;
    L visited=0,edges=0;
    explicit Join(int r):split(r),table(1U<<(r==5?20:17),NIL){
        entries.reserve(r==5?510000:42000);
        insert(solved,0,0);
    }
    U slot(L e)const{return ((e*0x9e3779b97f4a7c15ULL)>>24)&(table.size()-1);}
    void insert(const State& x,int d,U suffix){
        L e=key(x);U s=slot(e);
        B j=find(x.begin()+24,x.begin()+36,24)-x.begin();
        entries.push_back({e,pattern(x),suffix,table[s],B(d),B(suffix&15),j});
        table[s]=entries.size()-1;
        if(d<split)for(int m=0;m<16;m++)if(!d||allowTurn[m][suffix&15])
            insert(moveState(x,m^8),d+1,(suffix<<4)+m);
    }
    void search(const Input& in,int id,const State& x,string& front){
        visited++;
        L e=key(x);int last=front.empty()?-1:hexDigit(front.back());
        L pat=0;bool done=false;
        for(auto i=table[slot(e)];i!=NIL;i=entries[i].next){
            const auto& r=entries[i];
            if(r.edge!=e||r.depth+front.size()>in.radius||
               (!front.empty()&&(r.depth!=split||!allowTurn[last][r.first])))continue;
            edges++;
            if(!done){pat=pattern(x);done=true;}
            if(r.pattern!=pat)continue;
            string w=front;
            for(int j=0;j<r.depth;j++)w+=hexes[(r.suffix>>(4*j))&15];
            int f=frame[x[r.index]-24];
            auto y=goal[f];
            for(auto it=w.rbegin();it!=w.rend();it++)y=moveState(y,hexDigit(*it)^8);
            if(!same(y,in.mid))continue;
            check(equal(y.begin()+24,y.begin()+36,in.mid.begin()+24),"frame recovery");
            for(auto it=in.prefix.rbegin();it!=in.prefix.rend();it++)y=moveState(y,hexDigit(*it)^8);
            check(equal(y.begin()+24,y.begin()+36,in.root.begin()+24)&&same(y,in.root),"root recovery");
            bool boundary=in.prefix.empty()||w.empty()||allowTurn[hexDigit(in.prefix.back())][hexDigit(w.front())];
            found.push_back({id,w,f,y,boundary});
        }
        if(front.size()+split<in.radius)for(int m=0;m<16;m++)if(last<0||allowTurn[last][m]){
            front.push_back(hexes[m]);search(in,id,moveState(x,m),front);front.pop_back();
        }
    }
};
static vector<Input> inputs(const char* path){
    ifstream input(path);string root,prefix,mid;int r,d;
    vector<Input> queries;
    while(input>>root){
        check(bool(input>>prefix>>mid>>r>>d),"truncated input");
        if(prefix=="-")prefix.clear();
        check(0<=r&&r<=9&&d>=-1&&d<=r&&prefix.size()+r<=23,"budget");
        Input q{parseBody(root),parseBody(mid),prefix,r,d};
        State x=q.root;
        for(char c:prefix)x=moveState(x,hexDigit(c));
        check(equal(x.begin()+24,x.end(),q.mid.begin()+24),"prefix replay");
        queries.push_back(q);
    }
    check(input.eof()&&!queries.empty(),"input");
    return queries;
}
static void writeHits(const char* path,const vector<Input>& queries,const vector<Hit>& hits){
    vector<int> depth(queries.size(),24);
    ofstream out(path);
    for(auto& h:hits){
        depth[h.row]=min(depth[h.row],int(h.suffix.size()));
        out<<h.row<<'\t'<<(h.suffix.empty()?"-":h.suffix)<<'\t'<<h.f<<'\t'<<raw(h.x)<<'\t'<<h.boundary<<'\n';
    }
    for(int i=0;i<int(depth.size());i++)if(queries[i].d>=0)
        check(depth[i]==queries[i].d,"projected minimum");
    out.close();check(bool(out),"write");
}
}
#ifndef FAMILY_NAMES_LIBRARY
int main(int argc,char** argv)try{
    using namespace names;
    check(argc==4,"file split output");
    init();
    auto queries=inputs(argv[1]);
    int split=stoi(argv[2]);check(split==4||split==5,"split");
    auto t=Clock::now();Join join(split);double setup=ms(t);
    t=Clock::now();
    for(int i=0;i<int(queries.size());i++){
        string front;join.search(queries[i],i,queries[i].mid,front);
    }
    double search=ms(t);
    writeHits(argv[3],queries,join.found);
    cout<<"split "<<split<<" entries "<<join.entries.size()<<" setup_ms "<<setup<<" search_ms "<<search
        <<" visits "<<join.visited<<" edge_hits "<<join.edges<<" solutions "<<join.found.size()<<endl;
    return 0;
}catch(exception& e){cerr<<e.what()<<endl;return 1;}
#endif
