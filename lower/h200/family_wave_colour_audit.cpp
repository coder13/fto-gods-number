// Independent replay. No packed centre keys, edge ranks, or pullback tables.
#define FAMILY_WAVE_LIBRARY
#include "family_wave_check.cpp"
#include <chrono>
#include <vector>
using namespace std;
namespace {
using Site=Row<60>;
using Map=Row<16>;
constexpr int K=576,C=11520;
Model<60> a;
Model<72> b;
// Compose consecutive triples once. Both replay directions still run,
// in both models. Compile with -DWAVE_SCALAR for the one-turn control.
template<size_t N>struct Triples {
    Row<N> fwd[4096],rev[4096];
    void init(const Model<N>& model){
        auto& m=model.moves;
        for(int k=0;k<4096;k++){
            int x=k>>8,y=(k>>4)&15,z=k&15;
            fwd[k]=applyMove(applyMove(m[x],m[y]),m[z]);
            rev[k]=applyMove(applyMove(m[z^8],m[y^8]),m[x^8]);
            for(size_t i=0;i<N;i++)require(fwd[k][rev[k][i]]==i);
        }
    }
    Row<N> start(const Model<N>& model,int goal,const string& w)const{
#ifdef WAVE_SCALAR
        return model.start(goal,w);
#else
        int n=w.size(),r=n%3;
        auto id=[&](int j){return w[j]*256+w[j+1]*16+w[j+2];};
        auto x=model.goals[goal];
        for(int j=n;j>r;j-=3)x=applyMove(x,rev[id(j-3)]);
        for(int j=r-1;j>=0;j--)x=applyMove(x,model.moves[w[j]^8]);
        auto y=x;
        for(int j=0;j<r;j++)y=applyMove(y,model.moves[int(w[j])]);
        for(int j=r;j<n;j+=3)y=applyMove(y,fwd[id(j)]);
        require(y==model.goals[goal]);
        return x;
#endif
    }
};
Triples<60> native;
Triples<72> stickers;
Projection projection;
Row<24> corners[C];
Site pos[K],col[K],rot[12],actions[K];
struct First {Map turn;int frame;};
struct Last {Map turn;int goal[12];};
First first[K][12];
Last last[12][K];
Site inv(const Site& x){
    Site y{};
    for(int i=0;i<60;i++){require(x[i]<60);y[x[i]]=i;}
    for(int i=0;i<60;i++)require(y[x[i]]==i);
    return y;
}
template<size_t N>int locate(const Site (&xs)[N],const Site& x){
    auto i=find(begin(xs),end(xs),x);require(i!=end(xs));return i-xs;
}
Map renameMoves(const Site& p){
    Map r;auto q=inv(p);
    for(B m=0;m<16;m++)r[m]=locate(a.moves,applyMove(p,applyMove(a.moves[m],q)));
    return r;
}
void setup(const char* model,const char* physical){
    ifstream f(model,ios::binary),s(physical,ios::binary);
    Row<256> allow;
    load(s,a);load(s,b);load(s,projection);load(s,allow);require(s.peek()==EOF);
    a.validate();b.validate();
    native.init(a);stickers.init(b);
    for(auto i:projection.corner)require(i<72);
    for(auto i:projection.centre)require(i<72);
    for(auto& e:projection.edge)for(auto i:e)require(i<72);
    for(int r=0;r<12;r++){
        for(B v:b.goals[r])require(v<8);
        require(projection.project(b.goals[r])==a.goals[r]);
    }
    Site x;load(f,x);require(x==a.goals[0]);load(f,x);
    for(auto& move:a.moves){load(f,x);require(x==move);}
    load(f,x);load(f,corners);
    for(int i=0;i<K;i++){load(f,pos[i]);load(f,col[i]);}
    f.seekg(416888*13+4*60,ios::cur);load(f,rot);load(f,actions);require(f.peek()==EOF);
    for(int g=0;g<K;g++){
        Site ia=inv(actions[g]),ip=inv(pos[g]),ic=inv(col[g]);
        for(int r=0;r<12;r++){
            Site l=applyMove(ia,rot[r]),z=applyMove(rot[r],pos[g]);
            first[g][r]={renameMoves(l),locate(rot,applyMove(l,ip))};
            auto& t=last[r][g];t.turn=renameMoves(z);
            for(int j=0;j<12;j++)t.goal[j]=locate(a.goals,
                applyMove(ic,applyMove(a.goals[j],inv(z))));
        }
    }
}
struct Hit{uint64_t left,right;uint32_t key;uint16_t g,h;};
static_assert(sizeof(Hit)==24);
int frame(uint64_t v,int n){
    auto r=(v&((1ULL<<60)-1))>>(4*n);require(r<12);return r;
}
void replay(const Hit& t,const Site& body){
    int n=t.left>>60,m=t.right>>60;
    require(n<=10&&m<=13&&t.g<K&&t.h<K);
    auto& u=first[t.h][frame(t.left,n)];
    auto& v=last[u.frame][t.g];
    int goal=v.goal[frame(t.right,m)];
    string path(n+m,0);
    for(int i=0;i<n;i++)path[n-1-i]=u.turn[(t.left>>(4*i))&15];
    for(int i=0;i<m;i++)path[n+i]=v.turn[((t.right>>(4*i))&15)^8];
    Site x=body;
    copy_n(corners[t.key%C].begin(),24,x.begin());
    require(native.start(a,goal,path)==x);
    require(projection.project(stickers.start(b,goal,path))==x);
}
void variants(const string& s,Site* out){
    require(s.size()==72);
    Site x{};
    for(int j=0;j<36;j++)x[24+j]=stoul(s.substr(2*j,2),nullptr,16);
    const Row<4> p{36,37,38,41},q{39,40,42,43};
    auto j=p,k=q;
    int n=0;
    do{do{
        Site& y=out[n++];y=x;
        for(int i=36;i<60;i++){
            auto l=find(p.begin(),p.end(),x[i]);
            if(l!=p.end())y[i]=j[l-p.begin()];
            else{auto z=find(q.begin(),q.end(),x[i]);require(z!=q.end());y[i]=k[z-q.begin()];}
        }
    }while(next_permutation(k.begin(),k.end()));}while(next_permutation(j.begin(),j.end()));
    require(n==K);
}
}
#ifndef FAMILY_WAVE_COLOUR_AUDIT_LIBRARY
int main(int argc,char** argv)try{
    require(argc==7); // model physical panel bucket1 bucket2 output-prefix
    using Clock=chrono::steady_clock;
    auto start=Clock::now();
    setup(argv[1],argv[2]);ifstream panel(argv[3]);
    ifstream in[2];ofstream home[2];string base=argv[6];
    for(int i=0;i<2;i++){
        in[i].open(argv[4+i],ios::binary);home[i].open(base+to_string(i));
    }
    ofstream counts(base+".counts"),control(base+".first");
    double seconds[2]{};
    int j=0;string s;Site bodies[K];vector<B> flags(K*C);
    while(panel>>s){
        variants(s,bodies);fill(flags.begin(),flags.end(),0);
        int stat[3][K]{};
        for(int i=0;i<2;i++){
            auto t0=Clock::now();
            uint32_t n;load(in[i],n);require(n<=K*C);
            for(uint32_t k=0;k<n;k++){
                Hit t;load(in[i],t);require(t.key<K*C);
                auto& v=flags[t.key];require(!(v&(1<<i)));
                int name=t.key/C;
                replay(t,bodies[name]);
                stat[i][name]++;if(v==0)stat[2][name]++;
                v|=1<<i;
                auto save=[&](ostream& out,int id){
                    out<<"hit "<<id<<" "<<t.key%C<<" "<<t.left<<" "<<t.right<<" "<<t.g<<" "<<t.h<<"\n";
                };
                if(name==0)save(home[i],j);
                if(!j&&!i)save(control,name);
            }
            seconds[i]+=chrono::duration<double>(Clock::now()-t0).count();
        }
        for(int h=0;h<K;h++)counts<<stat[0][h]<<" "<<stat[1][h]<<" "<<stat[2][h]<<"\n";
        if(++j%100==0)cerr<<j<<" checked"<<endl;
    }
    require(panel.eof()&&j>0);
    for(int i=0;i<2;i++)require(in[i].peek()==EOF&&home[i].flush().good());
    require(counts.flush().good()&&control.flush().good());
    cout<<j<<" "<<seconds[0]<<" "<<seconds[1]<<" "<<chrono::duration<double>(Clock::now()-start).count()<<endl;
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
#endif
