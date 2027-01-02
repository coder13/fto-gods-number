// Recover all normal suffixes up to radius nine with the eight-layer
// template projection. The boundary with the supplied prefix is labelled
// separately and never used to throw witnesses away.
#define FAMILY_NAMES_LIBRARY
#include "family_wave_names.cpp"
#define GLOBAL_TEMPLATE_LIBRARY
#include "global_template.cpp"

namespace lift {
struct Pose {U e,v;S g;};
struct Arc {U e;S g;};
static Arc arc[N][16];
static B change[G][16],unrename[G][16];
static S chain[G][G];
static vector<U> offsets,keys;
static vector<S> down;
constexpr U miss=~U(0);
static U findKey(U e,U v){
    U i=offsets[e],j=offsets[e+1];
    while(i<j){
        U mid=i+(j-i)/2;
        if((keys[mid]>>4)<v)i=mid+1;
        else j=mid;
    }
    return i<offsets[e+1]&&(keys[i]>>4)==v?i:miss;
}
// g sends the raw move alphabet into this representative's frame.
static Pose normalize(U e,U v,S g){
    U best=v;S h=0;
    for(auto a:ties[e]){
        U z=sh[16][a]->apply(v);
        if(z<best){best=z;h=a;}
    }
    return {e,best,chain[g][h]};
}
static Pose startAt(const State& x){
    Edge a;copy_n(x.begin()+24,12,a.begin());
    auto [edge,g]=canonical(a);
    U v=0;
    for(int s=0;s<2;s++){
        Pattern y;
        for(int j=0;j<12;j++){
            B k=x[slots[s][j]];
            check(k>=36&&k<44&&alph[s][digit[k-36]]==k,"centre alphabet");
            y[j]=digit[k-36];
        }
        U r=rankPattern(y);check(r<P,"palette");
        v=v*P+r;
    }
    return normalize(edgeId.at(edgeCode(edge)),sh[16][g]->apply(v),g);
}
static Pose step(Pose x,int m){
    auto [e,g]=arc[x.e][m];
    return normalize(e,sh[m][g]->apply(x.v),chain[x.g][g]);
}
static void init(bool layers=true){
    names::init();
    ifstream f("model",ios::binary);
    read(f,solved);read(f,D);read(f,moves);read(f,corners);
    for(U g=0;g<G;g++){read(f,pos[g]);read(f,col[g]);}
    for(U i=0;i<N;i++){read(f,edges[i]);read(f,orderH[i]);}
    read(f,control);check(f.peek()==EOF&&solved==names::solved,"model");
    for(int j=0;j<16;j++)check(moves[j]==names::turn[j],"turn");
    threads=1;prepare();buildGraph();
    for(U e=0;e<N;e++)for(auto a:incoming[e])arc[a.from][a.m]={e,a.g};
    // Only the site component is needed to transport moves.
    map<State,S> ids;
    for(S i=0;i<G;i++)ids.emplace(pos[i],i);
    for(S i=0;i<G;i++){
        for(S j=0;j<G;j++){
            State z;for(int k=0;k<60;k++)z[k]=pos[i][pos[j][k]];
            chain[i][j]=ids.at(z);
        }
        for(B a=0;a<16;a++){
            int n=0;
            for(B b=0;b<16;b++){
                int k=0;while(k<60&&moves[a][pos[i][k]]==pos[i][moves[b][k]])k++;
                if(k==60){change[i][a]=b;unrename[i][b]=a;n++;}
            }
            check(n==1,"turn conjugation");
        }
    }
    if(!layers)return;
    auto [home,v]=query(solved);
    ifstream data("templates",ios::binary);
    Shell lists(N);lists[home].push_back(v<<4);
    for(int d=1;d<=8;d++)for(U e=0;e<N;e++){
        U n;read(data,n);check(n<=P*P,"bucket");
        auto& l=lists[e];size_t p=l.size();l.resize(p+n);
        if(n){
            data.read((char*)(l.data()+p),4*n);check(bool(data),"short layer");
            for(U j=p;j<l.size();j++){
                check(l[j]<P*P,"bad partition");
                l[j]=(l[j]<<4)|d;
            }
        }
    }
    keys.reserve(20908091);offsets.reserve(N+1);
    for(auto& l:lists){
        offsets.push_back(keys.size());
        sort(l.begin(),l.end());
        for(size_t i=1;i<l.size();i++)check((l[i-1]>>4)!=(l[i]>>4),"duplicate template");
        keys.insert(keys.end(),l.begin(),l.end());
    }
    offsets.push_back(keys.size());
    check(keys.size()==20908091,"radius eight");
}
static void buildMasks(){
    down.resize(keys.size(),0);
    for(U e=0;e<N;e++)for(U i=offsets[e];i<offsets[e+1];i++){
        U d=keys[i]&15;if(d>=8)continue;
        for(B m=0;m<16;m++){
            auto y=step({e,keys[i]>>4,0},m);
            auto j=findKey(y.e,y.v);
            check(j!=miss,"missing child");
            if((keys[j]&15)!=d+1)continue;
            int b=change[y.g][m^8];
            down[j]|=1u<<b;
            for(S g:ties[y.e])if(sh[16][g]->apply(y.v)==y.v)down[j]|=1u<<change[g][b];
        }
    }
    for(size_t i=0;i<keys.size();i++)check(bool(down[i])==bool(keys[i]&15),"parent");
}
struct Engine {
    vector<names::Hit> output;
    L probes=0,visits=0;
    string w;
    void accept(const names::Input& in,int id){
        int p=24;
        for(auto it=w.rbegin();it!=w.rend();it++)p=moves[names::hexDigit(*it)][p];
        int f=names::frame[in.mid[p]-24];
        auto x=names::goal[f];
        for(auto it=w.rbegin();it!=w.rend();it++)x=names::moveState(x,names::hexDigit(*it)^8);
        check(equal(x.begin()+24,x.begin()+36,in.mid.begin()+24)&&names::same(x,in.mid),"suffix recovery");
        for(auto it=in.prefix.rbegin();it!=in.prefix.rend();it++)x=names::moveState(x,names::hexDigit(*it)^8);
        check(equal(x.begin()+24,x.begin()+36,in.root.begin()+24)&&names::same(x,in.root),"root recovery");
        bool ok=w.empty()||in.prefix.empty()||names::allowTurn[names::hexDigit(in.prefix.back())][names::hexDigit(w.front())];
        output.push_back({id,w,f,x,ok});
    }
    void walk(Pose x,U j,int r,int last,const names::Input& in,int id){
        visits++;
        int d=j==miss?9:int(keys[j]&15);
        if(!d)accept(in,id);
        if(!r)return;
        U mask=!down.empty()&&j!=miss&&d==r?down[j]:65535;
        while(mask){
            int m=__builtin_ctz(mask);mask&=mask-1;
            int a=unrename[x.g][m];
            if(last>=0&&!names::allowTurn[last][a])continue;
            auto y=step(x,m);
            U k=findKey(y.e,y.v);
            probes++;
            if(k==miss||int(keys[k]&15)>=r)continue;
            w+=names::hexes[a];
            walk(y,k,r-1,a,in,id);
            w.pop_back();
        }
    }
    void run(const vector<names::Input>& queries){
        auto t=names::Clock::now();
        for(int i=0;i<int(queries.size());i++){
            auto& q=queries[i];
            auto x=startAt(q.mid);
            U j=findKey(x.e,x.v);
            walk(x,j,q.radius,-1,q,i);
        }
        cout<<"rows "<<queries.size()<<" probes "<<probes<<" visits "<<visits
            <<" answers "<<output.size()<<" elapsed_ms "<<names::ms(t)<<endl;
    }
};
}
#ifndef FAMILY_LIFT_LIBRARY
int main(int argc,char** argv)try{
    if(argc>=4&&!(argc&1)&&string(argv[1])=="--stream"){
        lift::init();lift::buildMasks();
        cout<<"setup_s "<<seconds()<<endl;
        for(int i=2;i<argc;i+=2){
            auto batch=names::inputs(argv[i]);
            lift::Engine engine;engine.run(batch);
            names::writeHits(argv[i+1],batch,engine.output);
        }
        return 0;
    }
    check(argc==3||argc==4,"inputs output [mask]");
    lift::init();
    cout<<"setup_s "<<seconds()<<endl;
    auto queries=names::inputs(argv[1]);
    lift::Engine e;e.run(queries);
    names::writeHits(argv[2],queries,e.output);
    if(getenv("FTO_REPEAT_LIFT"))for(int it=0;it<2;it++){
        lift::Engine again;again.run(queries);
    }
    if(argc==4){
        auto t=seconds();lift::buildMasks();
        cout<<"mask_setup_s "<<seconds()-t<<endl;
        lift::Engine f;f.run(queries);
        names::writeHits(argv[3],queries,f.output);
        if(getenv("FTO_REPEAT_LIFT"))for(int it=0;it<2;it++){
            lift::Engine again;again.run(queries);
        }
    }
    return 0;
}catch(exception& ex){cerr<<ex.what()<<endl;return 1;}
#endif
