// Retain alternative witnesses for targeted corner differences instead
// of only the first collision. All emitted paths require physical replay.
#define PACKED_LIBRARY
#include "twist_packed.cpp"
#include <tuple>
#include <set>
using Meeting=tuple<S,U,L,L,S,int,int>;
static Corner inverseCorner[C];
static S canonicalCorner[C],rootCorner;
static U home;
static bool wanted[C];
static void init(){
    ifstream f("model",ios::binary);
    read(f,solved);read(f,D);read(f,moves);read(f,corners);
    for(int g=0;g<G;g++){read(f,pos[g]);read(f,col[g]);}
    for(U i=0;i<N;i++){read(f,edges[i]);read(f,orderH[i]);}
    read(f,control);check(f.peek()==EOF,"model tail");
    buildMoves();buildGraph();
    home=edgeOf(control[0]);rootCorner=pack(solved)>>48;
    check(orderH[home]==48,"stabilizer");
    vector<S> todo{rootCorner};
    bool seen[C]={};
    seen[rootCorner]=true;iota(inverseCorner[rootCorner].begin(),inverseCorner[rootCorner].end(),0);
    for(size_t i=0;i<todo.size();i++){
        auto j=todo[i];
        S k=j;
        for(S g:ties[home])k=min(k,symCorner[g][j]);
        canonicalCorner[j]=k;
        for(U a=0;a<16;a++){
            auto v=moveCorner[a][j];
            Corner h;
            for(U t=0;t<24;t++)h[t]=moves[a^8][inverseCorner[j][t]];
            if(!seen[v]){inverseCorner[v]=h;seen[v]=true;todo.push_back(v);}
            check(inverseCorner[v]==h,"corner transport");
        }
    }
    check(todo.size()==C,"corner orbit");
    ifstream targets("wanted");S k;
    while(targets>>k){
        check(k<C&&k==canonicalCorner[k]&&!wanted[k],"duplicate/noncanonical corner");
        wanted[k]=true;
    }
    check(targets.eof()&&count(wanted,wanted+C,true)>0,"request list");
}
static void tracePair(ofstream& out,const vector<Layer>& hist,int d,U e,L v){
    while(true){
        out<<' '<<e<<' '<<v;
        if(!d)return;
        --d;
        bool found=false;
        for(auto a:incoming[e]){
            for(L x:hist[d][a.from])if(transport<false>(e,x,a)==v){
                e=a.from;v=x;found=true;break;
            }
            if(found)break;
        }
        check(found,"no predecessor");
    }
}
struct Candidate{L raw;S g;B depth;U next;};
struct HashJoin {
    static constexpr U none=~U(0);
    vector<Candidate> data;
    vector<U> heads;
    void clear(size_t n){
        size_t k=16;while(k<2*n)k*=2;
        heads.assign(k,none);data.clear();
    }
    U slot(L y)const{
        return U(((y^(y>>23))*0x9e3779b97f4a7c15ULL>>16)&(heads.size()-1));
    }
    void insert(L x,S g,B d){
        L y=g?centre[16][g](x):(x&MASK);
        U i=slot(y);
        data.push_back({x,g,d,heads[i]});
        heads[i]=U(data.size()-1);
    }
    void match(vector<Meeting>& bucket,U e,L x,B a,B d) const {
        S i=x>>48;
        for(U j=heads[slot(x&MASK)];j!=none;j=data[j].next){
            auto [y,g,b,n]=data[j];
            if(a!=d&&b!=d)continue;
            if((x&MASK)!=(g?centre[16][g](y):y&MASK))continue;
            S k=symCorner[g][y>>48];
            if(k==i)continue;
            Corner z;
            for(int p=0;p<24;p++)z[p]=corners[k][inverseCorner[i][p]];
            S r=canonicalCorner[as_const(cornerId).at(cornerCode(z))];
            if(wanted[r])bucket.emplace_back(r,e,x,y,g,a,b);
        }
    }
};
int main(int argc,char**argv)try{
    check(argc==3,"depth threads");
    int depth=stoi(argv[1]);threads=stoi(argv[2]);
    check(depth>=2&&depth<=10&&threads>=1&&threads<=6,"arguments");
    init();
    vector<Layer> hist(depth);
    hist[0].resize(N);hist[0][home].push_back(pack(control[0]));
    cout<<"setup "<<seconds()<<endl;
    for(int d=1;d<=depth;d++){
        vector<Bucket>* store=nullptr;
        if(d<depth){hist[d].resize(N);store=&hist[d];}
        vector<U> sizes(N);
        vector<vector<Meeting>> matchesHere(N);
        const auto& last=hist[d-1];
        parallel(N,[&](U e){
            size_t n=0;
            for(auto a:incoming[e])n+=last[a.from].size();
            if(!n)return;
            thread_local Keys seen;
            thread_local Bucket out;
            thread_local HashJoin join;
            seen.clear(n+last[e].size()+(d>1?hist[d-2][e].size():0));
            out.clear();
            if(d>1)for(L x:hist[d-2][e])seen.insert(x);
            for(L x:last[e])seen.insert(x);
            for(auto a:incoming[e])for(L x:last[a.from]){
                L v=transport<false>(e,x,a);
                if(seen.insert(v))out.push_back(v);
            }
            sizes[e]=U(out.size());
            if(d>=8&&!out.empty()){
                join.clear((out.size()+last[e].size())*orderH[e]);
                for(int r:{d,d-1})for(L x:r==d?out:last[e]){
                    join.insert(x,0,r);
                    for(S g:ties[e])join.insert(x,g,r);
                }
                for(int r:{d,d-1})for(L x:r==d?out:last[e])
                    join.match(matchesHere[e],e,x,r,d);
            }
            if(store)(*store)[e]=out;
        });
        L n=0;ofstream file("seams"+to_string(d));
        for(auto& v:matchesHere)for(auto [k,e,x,y,g,a,b]:v){
            file<<k<<" "<<g<<" "<<a<<" "<<b;
            tracePair(file,hist,a,e,x);tracePair(file,hist,b,e,y);
            file<<"\n";++n;
        }
        file.close();check(bool(file),"write failure");
        cout<<d<<" states "<<accumulate(sizes.begin(),sizes.end(),L(0))
            <<" pairs "<<n<<" elapsed "<<seconds()<<endl;
    }
}catch(const exception& ex){cerr<<ex.what()<<endl;return 1;}
