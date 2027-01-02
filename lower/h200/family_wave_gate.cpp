// Exact corner filters on the family_wave_free factors. Negative conclusions
// concern only the specified path lists, never unrestricted distance.
#define FAMILY_WAVE_FREE_LIBRARY
#define FAMILY_WAVE_GATE
#include "family_wave_free.cpp"
namespace gate {
constexpr U Shapes=15400,Chunk=64,Strips=C/Chunk,FamilyCount=R*24;
static_assert(C%Chunk==0&&FamilyCount%64==0);
using Mask=vector<L>;
array<U,R> shape;
array<B,R> label;
array<S,C> inverseCorner;
S unsym[K][C];
void tables(){
    map<Twelve,U> id;
    vector<U> num(Shapes);
    for(U r=0;r<R;r++){
        auto a=rows[r];Row<4> seen{4,4,4,4};B n=0;
        for(B& x:a){
            if(seen[x]==4)seen[x]=n++;
            x=seen[x];
        }
        U s=id.emplace(a,id.size()).first->second;
        require(s<Shapes&&num[s]<24);
        shape[r]=s;label[r]=num[s]++;
    }
    require(id.size()==Shapes);
    for(int w=0;w<C;w++){
        Row<24> y;
        for(int j=0;j<24;j++)y[cornerSite[w][j]]=a.goals[0][j];
        S i=lookup.at(code(y));require(corners[i]==y);
        inverseCorner[w]=i;
        for(int j=0;j<C;j++)require(pull[w][pull[i][j]]==j);
    }
}
struct Entry {U other;S k;B id;B pad;};
struct Index {
    vector<U> base;
    vector<Entry> data;
    void build(const vector<L>& v,int d){
        base.assign(Shapes*Strips+1,0);
        data.resize(v.size());
        auto slot=[&](L x){return shape[d?x/C%R:x/C/R]*Strips+x%C/Chunk;};
        for(L x:v)base[slot(x)+1]++;
        partial_sum(base.begin(),base.end(),base.begin());
        auto cur=base;
        for(L x:v){
            U r=x/C%R,l=x/C/R;
            data[cur[slot(x)]++]={d?l:r,S(x%C),label[d?r:l],0};
        }
    }
};
struct Query {
    U base;S iw,g;
    Row<24> name;
};
struct Panel {
    Bank bank;
    Index index[2];
    vector<Query> query;
    array<U,C> mass{};
    void loadAll(const string& path,int jobs){
        Site edges;
        bank.readLeft(path,edges);
        auto v=bank.loadValues(path,edges,jobs);
        for(L x:v)mass[x%C]++;
        for(int d=0;d<2;d++)index[d].build(v,d);
        array<bool,K> done{};
        for(auto& p:bank.left){
            if(!done[p.g]){
                for(int j=0;j<C;j++)unsym[p.g][sym[p.g][j]]=j;
                for(int j=0;j<C;j++)require(sym[p.g][unsym[p.g][j]]==j);
                done[p.g]=true;
            }
            U s=shape[p.fixed[0]],seen=0;
            Query q{s*Strips,inverseCorner[p.w],p.g,{}};
            for(B i=0;i<24;i++){
                require(shape[p.fixed[i]]==s);
                B b=label[p.fixed[i]];seen|=1U<<b;q.name[b]=i;
            }
            require(seen==(1u<<24)-1);
            query.push_back(q);
        }
        cerr<<"index "<<path<<" unique "<<v.size()<<" setup_end "<<seconds()<<endl;
    }
    S need(const Query& q,int k)const{return unsym[q.g][pull[q.iw][k]];}
    // All A and B colourings, before identifying overlapping products.
    L volume(int k)const{
        L n=0;
        for(auto& q:query)n+=mass[need(q,k)];
        return n;
    }
    L select(int k,Mask& hit)const{
        L pairs=0;
        for(size_t j=0;j<query.size();j++){
            auto& p=bank.left[j];auto& q=query[j];
            S y=need(q,k);
            auto& idx=index[p.d];
            U slot=q.base+y/Chunk;
            for(U i=idx.base[slot];i<idx.base[slot+1];i++){
                auto& e=idx.data[i];
                if(e.k!=y)continue;
                pairs++;
                U r=Transform(p).apply({rows[e.other],0,0});
                U id=R*q.name[e.id]+r;
                hit[id>>6]|=1ULL<<(id&63);
            }
        }
        return pairs;
    }
};
L countBits(const Mask& a){
    L n=0;for(L x:a)n+=__builtin_popcountll(x);return n;
}
void run(const vector<Panel>& panels,const vector<int>& probes,const string& out,int jobs){
    ofstream log(out+".tsv"),raw(out+".bits",ios::binary);
    vector<Mask> hits(probes.size(),Mask(FamilyCount/64));
    vector<array<L,2>> counts(probes.size());
    vector<L> mass(probes.size());
    double start=seconds();
    vector<thread> pool;atomic<U> cursor{0};
    for(int t=0;t<jobs;t++)pool.emplace_back([&](){
        for(;;){
            U j=cursor.fetch_add(1);if(j>=probes.size())return;
            for(U i=0;i<panels.size();i++){
                auto& b=panels[i];
                counts[j][i]=b.select(probes[j],hits[j]);
                mass[j]+=b.volume(probes[j]);
            }
        }
    });
    for(auto& t:pool)t.join();
    cerr<<"probe_s "<<seconds()-start<<endl;
    Mask open(FamilyCount/64,~L(0));
    for(U j=0;j<probes.size();j++){
        raw.write((const char*)hits[j].data(),FamilyCount/8);
        for(U i=0;i<open.size();i++)open[i]&=hits[j][i];
        log<<probes[j]<<"\t"<<mass[j]<<"\t"<<counts[j][0]<<"\t"<<counts[j][1]
           <<"\t"<<countBits(hits[j])<<"\t"<<countBits(open)<<"\n";
    }
    require(raw.flush().good()&&log.flush().good());
    cerr<<"probes "<<probes.size()<<" remaining "<<countBits(open)<<" elapsed "<<seconds()<<endl;
}
}
#ifndef FAMILY_WAVE_GATE_LIBRARY
int main(int argc,char** argv)try{
    require(argc==8||argc==9);
    int jobs=stoi(argv[6]);require(1<=jobs&&jobs<=4);
    setup(argv[1],argv[2]);init();gate::tables();
    ifstream panel(argv[3]),request(argv[4]);string s;require(bool(panel>>s));variants(s,target);
    for(int c=36;c<44;c++)require(count(target[0].begin()+36,target[0].end(),c)==3);
    for(int j=36;j<60;j++)require(side[target[0][j]-36]==side[a.goals[0][j]-36]);
    int k;vector<int> probes;
    while(request>>k){require(k>=0&&k<C);probes.push_back(k);}
    require(request.eof()&&!probes.empty()&&probes.size()<=256);
    vector<gate::Panel> banks(argc-7);
    for(int i=7;i<argc;i++)banks[i-7].loadAll(argv[i],jobs);
    gate::run(banks,probes,argv[5],jobs);
    return 0;
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
#endif
