// Store every internally normal suffix with its template in eight bytes.
// Exact-length buckets give the length for free. No distance-table dependency.
#define FAMILY_LIFT_LIBRARY
#include "family_wave_lift.cpp"
#define FAMILY_WAVE_LIBRARY
#include "family_wave_check.cpp"
namespace routes {
using namespace lift;
// Store all chunks of at most three turns, including internal cancellations.
// Inverse chunks use the same verified table with reversed move labels.
template<size_t W> struct Chunks{
    vector<Row<W>> table;
    static int code(const string& s,size_t i,size_t n){
        int k=0;
        for(size_t j=0;j<n;j++)k=k*16+B(s[i+j])+1;
        return k;
    }
    void init(const Model<W>& model){
        table.resize(1+16+256+4096);
        iota(table[0].begin(),table[0].end(),B(0));
        for(size_t j=1;j<table.size();j++)
            table[j]=applyMove(table[(j-1)/16],model.moves[(j-1)%16]);
    }
    Row<W> play(Row<W> x,const string& path)const{
        for(size_t i=0;i<path.size();i+=3)
            x=applyMove(x,table[code(path,i,min<size_t>(3,path.size()-i))]);
        return x;
    }
};
struct Replay {
    Model<60> native;
    Model<72> physical;
    Chunks<60> a;
    Chunks<72> b;
    Projection projection;
    B allow[256];
    explicit Replay(const char* file){
        ifstream input(file,ios::binary);
        load(input,native);load(input,physical);load(input,projection);load(input,allow);
        check(input.peek()==EOF,"replay table");
        native.validate();physical.validate();
        a.init(native);b.init(physical);
        for(auto& g:physical.goals)for(B v:g)check(v<8,"colour");
        for(auto i:projection.corner)check(i<72,"corner");
        for(auto i:projection.centre)check(i<72,"centre");
        for(auto& pair:projection.edge)for(auto i:pair)check(i<72,"edge");
        for(int i=0;i<12;i++)check(projection.project(physical.goals[i])==native.goals[i],"goal");
    }
    void verify(const names::Hit& h,const names::Input& q,bool chunks)const{
        string path;
        for(char c:q.prefix)path+=char(names::hexDigit(c));
        for(char c:h.suffix){
            B m=names::hexDigit(c);
            if(path.size()>q.prefix.size())check(allow[16*B(path.back())+m],"normal");
            path+=char(m);
        }
        check(path.size()<=23&&h.suffix.size()<=q.radius,"length");
        string inv(path.rbegin(),path.rend());
        for(auto& m:inv)m^=8;
        if(!chunks){
            check(native.start(h.f,path)==h.x&&projection.project(physical.start(h.f,path))==h.x,"solution");
            check(native.start(0,inv)==projection.project(physical.start(0,inv)),"inverse");
            return;
        }
        auto x=a.play(native.goals[h.f],inv);
        auto y=b.play(physical.goals[h.f],inv);
        check(x==h.x&&projection.project(y)==x&&a.play(x,path)==native.goals[h.f]
              &&b.play(y,path)==physical.goals[h.f],"chunk replay");
        x=a.play(native.goals[0],path);
        y=b.play(physical.goals[0],path);
        check(projection.project(y)==x&&a.play(x,inv)==native.goals[0]
              &&b.play(y,inv)==physical.goals[0],"chunk inverse");
    }
};
static constexpr L low=(L(1)<<36)-1;
static vector<U> startAtDepth[10];
static vector<L> entries[10];
#ifdef FAMILY_RADIX
static vector<U> buckets;
static void prepareBuckets(){
    buckets.reserve(N*32+1);
    for(U e=0;e<N;e++){
        U i=startAtDepth[9][e],end=startAtDepth[9][e+1];
        for(U k=0;k<32;k++){
            buckets.push_back(i);
            while(i<end&&(entries[9][i]>>59)==k)i++;
        }
        check(i==end,"bucket");
    }
    buckets.push_back(entries[9].size());
    cout<<"directory_bytes "<<4*buckets.size()<<" s "<<seconds()<<endl;
}
#endif
static B opposite[16];
static L transport(L w,int d,const B* rename){
    L out=0;
    // Re-sort disjoint pairs of opposite turns after a site symmetry.
    for(int i=0;i<d;i++){
        int a=rename[w&15];w>>=4;
        if(i+1<d && !names::allowTurn[a][rename[w&15]]){
            int b=rename[w&15];w>>=4;
            out|=L(b+16*a)<<(4*i);i++;
        }else out|=L(a)<<(4*i);
    }
    return out;
}
static void build(){
    for(B a=0;a<16;a++){
        int n=0;
        for(B b=0;b<8;b++)if((a&7)!=b &&
            (!names::allowTurn[a][b]||!names::allowTurn[b][a])){opposite[a]=b;n++;}
        check(n==1,"opposite pair");
    }
    auto [home,v0]=query(solved);
    array<L,16> counts{};counts.fill(1);
    for(int d=0;d<=9;d++){
        auto& dst=entries[d];auto& index=startAtDepth[d];
        L expected=d?accumulate(counts.begin(),counts.end(),L(0)):1;
        dst.reserve(expected/48+100000);
        index.reserve(N+1);
        L mass=0;
        vector<L> tmp;
        for(U e=0;e<N;e++){
            index.push_back(dst.size());tmp.clear();
            if(!d){
                if(e==home)tmp.push_back(L(v0)<<36);
            }else for(auto a:incoming[e]){
                auto& src=entries[d-1];auto& off=startAtDepth[d-1];
                auto& lut=*sh[a.m][a.g];
                int b=a.m^8;
                for(U j=off[a.from];j<off[a.from+1];j++){
                    L w=src[j]&low;
                    // A normal path has maximal commuting runs of length
                    // one or two, with each face appearing only once per run.
                    if(d>=2 && (w&7)==(b&7))continue;
                    if(d>=3 && (w&7)==opposite[b] && ((w>>4)&7)==(b&7))continue;
                    U v=lut.apply(src[j]>>36);
                    auto add=[&](S g){
                        L path=transport((w<<4)|b,d,change[g]);
                        tmp.push_back((L(v)<<36)|path);
                    };
                    if(ties[e].empty())add(a.g);
                    else{
                        auto y=normalize(e,v,a.g);
                        v=y.v;add(y.g);
                        for(S h:ties[e])if(sh[16][h]->apply(v)==v)add(chain[y.g][h]);
                    }
                }
            }
            sort(tmp.begin(),tmp.end());
            tmp.erase(unique(tmp.begin(),tmp.end()),tmp.end());
            dst.insert(dst.end(),tmp.begin(),tmp.end());
            if(ties[e].empty())mass+=48*tmp.size();
            else for(auto x:tmp){
                U v=x>>36,h=1;
                for(S g:ties[e])h+=sh[16][g]->apply(v)==v;
                check(48%h==0,"stabilizer");mass+=48/h;
            }
        }
        index.push_back(dst.size());
        cout<<"depth "<<d<<" entries "<<dst.size()<<" paths "<<mass<<" expected "<<expected<<" s "<<seconds()<<endl;
        check(mass==expected,"path mass");
        if(d){
            auto prev=counts;counts.fill(0);
            for(int a=0;a<16;a++)for(int b=0;b<16;b++)if(names::allowTurn[a][b])counts[a]+=prev[b];
        }
    }
    // The top four move bits in all shorter records are unused. Put
    // the length there so that two bucket searches cover all ten layers.
    auto& small=entries[0];auto& offsets=startAtDepth[0];
    vector<L> combined;vector<U> indices;
    size_t total=0;
    for(int d=0;d<=8;d++)total+=entries[d].size();
    combined.reserve(total);indices.reserve(N+1);
    for(U e=0;e<N;e++){
        indices.push_back(combined.size());
        for(int d=0;d<=8;d++){
            auto& off=startAtDepth[d];
            for(U j=off[e];j<off[e+1];j++)combined.push_back(entries[d][j]|(L(d)<<32));
        }
        sort(combined.begin()+indices.back(),combined.end());
    }
    indices.push_back(combined.size());
    small.swap(combined);offsets.swap(indices);
    for(int d=1;d<=8;d++){vector<L>().swap(entries[d]);vector<U>().swap(startAtDepth[d]);}
    cout<<"resident_bytes "<<8*(small.size()+entries[9].size())+8*(N+1)<<" s "<<seconds()<<endl;
}
static void run(const vector<names::Input>& queries,const char* out,const Replay& replay){
    Engine engine;
    vector<Pose> poses;
    auto t=names::Clock::now();
    for(auto& q:queries)poses.push_back(lift::startAt(q.mid));
    double prep=names::ms(t);t=names::Clock::now();
#ifdef FAMILY_RADIX
    auto prefetch=[&](Pose x){
        U i=x.e*32+(x.v>>23);
        for(int bank:{0,9}){
            auto& off=bank?buckets:startAtDepth[0];
            U k=bank?i:x.e;
            U a=off[k],b=off[k+1];
            if(a<b)__builtin_prefetch(&entries[bank][(a+b)/2],0,1);
        }
    };
    for(U j=0;j<min<size_t>(64,poses.size());j++)prefetch(poses[j]);
#endif
    for(U i=0;i<queries.size();i++){
        auto& q=queries[i];auto x=poses[i];L key=L(x.v)<<36;
#ifdef FAMILY_RADIX
        if(i+64<poses.size())prefetch(poses[i+64]);
#endif
        for(int bank:{0,9}){
            if(bank>q.radius)break;
            auto& vec=entries[bank];
#ifdef FAMILY_RADIX
            U k=bank?x.e*32+(x.v>>23):x.e;
            auto& off=bank?buckets:startAtDepth[0];
#else
            U k=x.e;
            auto& off=startAtDepth[bank];
#endif
            auto l=vec.begin()+off[k],r=vec.begin()+off[k+1];
            if(l==r)continue;
            for(auto j=lower_bound(l,r,key);j!=r&&(*j>>36)==x.v;j++){
                int d=bank?9:int((*j>>32)&15);
                if(d>q.radius)continue;
                L w=transport(*j&low,d,unrename[x.g]);
                engine.w.clear();
                for(int k=0;k<d;k++){engine.w+=names::hexes[w&15];w>>=4;}
                engine.accept(q,i);
            }
        }
    }
    double lookup=names::ms(t);t=names::Clock::now();
    for(auto& h:engine.output)replay.verify(h,queries[h.row],true);
    double fast=names::ms(t);t=names::Clock::now();
    if(getenv("FTO_REFERENCE_REPLAY"))
        for(auto& h:engine.output)replay.verify(h,queries[h.row],false);
    cout<<"rows "<<queries.size()<<" solutions "<<engine.output.size()<<" prep_ms "<<prep
        <<" lookup_ms "<<lookup<<" replay_ms "<<fast<<" reference_ms "<<names::ms(t)<<endl;
    names::writeHits(out,queries,engine.output);
}
}
int main(int argc,char** argv)try{
    check(argc>=4&&!(argc&1),"physical-model inputs output [inputs output ...]");
    routes::Replay replay(argv[1]);
    lift::init(false);
    cout<<"setup_s "<<seconds()<<endl;
    routes::build();
#ifdef FAMILY_RADIX
    routes::prepareBuckets();
#endif
    for(int i=2;i<argc;i+=2)routes::run(names::inputs(argv[i]),argv[i+1],replay);
    return 0;
}catch(exception& ex){cerr<<ex.what()<<endl;return 1;}
