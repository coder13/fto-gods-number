// Leave the second palette completely free. Replay each path factor once.
#define FAMILY_WAVE_COLOUR_AUDIT_LIBRARY
#include "family_wave_colour_audit.cpp"
#include <atomic>
#include <thread>
#include <map>
#include <unordered_map>
#include <numeric>
#if defined(__aarch64__) && !defined(FREE_SCALAR)
#include <arm_neon.h>
#endif

namespace {
#define require(ok) do { if(!(ok)) throw runtime_error(string("invalid factor at line ")+to_string(__LINE__)+": "+#ok); } while(false)
using U=uint32_t;using S=uint16_t;using L=uint64_t;
using Twelve=Row<12>;
const auto epoch=chrono::steady_clock::now();
double seconds(){return chrono::duration<double>(chrono::steady_clock::now()-epoch).count();}
constexpr U R=369600;
constexpr B alphabet[2][4]={{36,37,38,41},{39,40,42,43}};
constexpr B digit[8]={0,1,2,0,1,3,2,3};
constexpr B side[8]={0,0,0,1,1,0,1,1};
Twelve sites[2],rows[R];
B indexAt[60];
U offset6[4096],order6[4096];
#ifdef FREE_SCALAR
// Independent rank by first ten labels and the order of the remaining two.
U byPrefix[1<<21];
U index12(U v){return ((v>>4)<<1)|((v&3)<((v>>2)&3));}
#endif
Site target[K],ip[K],ic[K],ia[K];
S sym[K][C];
vector<Row<24>> cornerSite(C);
vector<array<S,C>> pull(C);
unordered_map<L,S> lookup;
L code(const Row<24>& x){
    L v=0;for(int i=0;i<24;i++)if(i%4<2)v=v*8+x[i];return v;
}
S corner(const Site& s){
    Row<24> x;copy_n(s.begin(),24,x.begin());
    S k=lookup.at(code(x));require(corners[k]==x);return k;
}
U pack12(const Twelve& x){
    U k=0;for(B v:x)k=k*4+v;return k;
}
U rank12(U code){return offset6[code>>12]+order6[code&4095];}
U palette(const Site& x,int d){
    U v=0;for(B j:sites[d]){
        B c=x[j];require(c>=36&&c<44&&side[c-36]==d);v=v*4+digit[c-36];
    }
    return rank12(v);
}
void init(){
    int size[2]{};
    for(int j=36;j<60;j++){
        int d=side[a.goals[0][j]-36];require(size[d]<12);
        indexAt[j]=size[d];sites[d][size[d]++]=j;
    }
    // A six-site prefix determines the permissible suffix multiplicities.
    map<array<int,4>,U> counts;
    array<int,4> hist[4096]{};
    for(U x=0;x<4096;x++){
        for(int i=0;i<6;i++)hist[x][(x>>(2*i))&3]++;
        order6[x]=counts[hist[x]]++;
    }
    U total=0;
    for(U x=0;x<4096;x++){
        array<int,4> rest;for(int i=0;i<4;i++)rest[i]=3-hist[x][i];
        offset6[x]=total;total+=counts[rest];
    }
    require(total==R);
    Twelve t{0,0,0,1,1,1,2,2,2,3,3,3};
    U r=0;do{require(rank12(pack12(t))==r);rows[r++]=t;}while(next_permutation(t.begin(),t.end()));
    require(r==R);
#ifdef FREE_SCALAR
    fill_n(byPrefix,1<<21,~U(0));
    for(U i=0;i<R;i++){
        U h=index12(pack12(rows[i]));require(byPrefix[h]==~U(0));byPrefix[h]=i;
    }
#endif
    for(int i=0;i<K;i++){ip[i]=inv(pos[i]);ic[i]=inv(col[i]);ia[i]=inv(actions[i]);}
    for(int i=0;i<C;i++)require(lookup.emplace(code(corners[i]),i).second);
    S next[16][C];
    for(int i=0;i<C;i++)for(int m=0;m<16;m++){
        Row<24> x;for(int j=0;j<24;j++)x[j]=corners[i][a.moves[m][j]];
        next[m][i]=lookup.at(code(x));require(corners[next[m][i]]==x);
    }
    S home=corner(a.goals[0]);vector<S> q{home};vector<B> visited(C);visited[home]=1;
    iota(cornerSite[home].begin(),cornerSite[home].end(),0);
    iota(pull[home].begin(),pull[home].end(),0);
    for(size_t i=0;i<q.size();i++)for(int m=0;m<16;m++){
        S x=q[i],y=next[m][x];Row<24> t;
        for(int j=0;j<24;j++)t[j]=cornerSite[x][a.moves[m][j]];
        if(visited[y]){require(t==cornerSite[y]);continue;}
        visited[y]=1;q.push_back(y);cornerSite[y]=t;
        for(int k=0;k<C;k++)pull[y][k]=pull[x][next[m^8][k]];
    }
    require(q.size()==C);
}
void symmetry(S g){
    static bool ready[K]{};
    if(ready[g])return;
    ready[g]=true;
    for(int i=0;i<C;i++){
        Row<24> x;for(int j=0;j<24;j++)x[j]=ic[g][corners[i][ip[g][j]]];
        sym[g][i]=lookup.at(code(x));require(corners[sym[g][i]]==x);
    }
}
struct Prefix {
    U fixed[24]; // right palette rank per naming of A
    S w,g;
    B d;
    Row<16> gather{},recolour{};
#ifdef FAMILY_WAVE_GATE
    Row<16> fixedSite{};
#endif
#ifdef FREE_SCALAR
    Twelve scatter;
#endif
};
struct Item {Twelve other;S k,pad;};
static_assert(sizeof(Item)==16);
struct Bank {
    vector<Prefix> left;
    vector<U> begin[2];
    vector<Item> endpoints[2];
    L nleft=0,nright=0;
    void readLeft(const string& base,Site& edge){
        ifstream f(base+".left",ios::binary);require(f.good());
        while(f.peek()!=EOF){
            L token;S g,h;load(f,token);load(f,g);load(f,h);
            int n=token>>60;require(n<=10&&g<K&&h<K);
            int r=frame(token,n);
            auto& fixed=first[h][r];
            Site w=rot[0],u=rot[r];
            for(int j=n-1;j>=0;j--){
                B m=(token>>(4*j))&15;
                u=applyMove(u,a.moves[m]);
                w=applyMove(w,a.moves[fixed.turn[m]]);
            }
            w=applyMove(w,rot[fixed.frame]);
            require(w==applyMove(ia[h],applyMove(u,ip[h])));
            Site v=applyMove(w,pos[g]),iv=inv(v);
            Site x=applyMove(col[g],applyMove(target[0],v));
            if(!nleft)edge=x;
            require(equal(x.begin()+24,x.begin()+36,edge.begin()+24));
            Prefix p{};p.g=g;p.w=corner(applyMove(a.goals[0],w));
            require(equal(w.begin(),w.begin()+24,cornerSite[p.w].begin()));
            symmetry(g);
            require(v[sites[0][0]]>=36);
            p.d=side[a.goals[0][v[sites[0][0]]]-36];
#ifdef FREE_SCALAR
            for(int i=0;i<12;i++)p.scatter[i]=indexAt[v[sites[1-p.d][i]]];
#endif
            // A ends up on d. Invert the other side's site and colour actions.
            for(B j:sites[p.d])require(v[j]>=36&&side[a.goals[0][v[j]]-36]==0);
#ifdef FAMILY_WAVE_GATE
            for(int j=0;j<12;j++)p.fixedSite[11-j]=indexAt[v[sites[p.d][j]]];
#endif
            for(int j=0;j<12;j++){
                B s=iv[sites[1][j]];
                require(s>=36&&side[a.goals[0][s]-36]==1-p.d);
                p.gather[11-j]=indexAt[s];
            }
            for(int i=0;i<4;i++){
                B c=ic[g][alphabet[1-p.d][i]];
                require(c>=36&&c<44&&side[c-36]==1);p.recolour[i]=digit[c-36];
            }
            for(int i=0;i<24;i++){
                U value=0;
                for(B j:sites[p.d])value=4*value+digit[col[g][target[i*24][v[j]]]-36];
                p.fixed[i]=rank12(value);
            }
            left.push_back(p);nleft++;
        }
        require(nleft>0);
    }
    vector<L> loadValues(const string& base,const Site& edge,int workers){
        ifstream f(base+".right",ios::binary);require(f.good());
        f.seekg(0,ios::end);
        auto size=f.tellg();require(size>0&&size%8==0&&size<(1LL<<29));
        vector<L> values(size/8);
        f.seekg(0);require(bool(f.read((char*)values.data(),size)));
        atomic<U> cursor{0};
        auto replayToken=[&](L token){
            int n=token>>60;require(n<=13);
            int r=frame(token,n);
            string w(n,0);for(int j=0;j<n;j++)w[j]=((token>>(4*j))&15)^8;
            Site x=native.start(a,r,w);
            require(projection.project(stickers.start(b,r,w))==x);
            require(equal(x.begin()+24,x.begin()+36,edge.begin()+24));
            return (L(palette(x,0))*R+palette(x,1))*C+corner(x);
        };
        vector<thread> pool;
        vector<exception_ptr> errors(workers);
        for(int i=0;i<workers;i++)pool.emplace_back([&,i]{
            try{
                for(;;){
                    U k=cursor.fetch_add(4096);
                    if(k>=values.size())return;
                    for(U j=k;j<min<U>(k+4096,values.size());j++)values[j]=replayToken(values[j]);
                }
            }catch(...){errors[i]=current_exception();}
        });
        for(auto& t:pool)t.join();
        for(auto& e:errors)if(e)rethrow_exception(e);
        nright=values.size();require(nright>0);
        cerr<<"replayed "<<nright<<" at "<<seconds()<<endl;
        sort(values.begin(),values.end());
        values.erase(unique(values.begin(),values.end()),values.end());
        return values;
    }
    void readRight(const string& base,const Site& edge,int workers){
        auto values=loadValues(base,edge,workers);
        for(int d=0;d<2;d++){
            auto& t=begin[d];t.resize(R+1);endpoints[d].resize(values.size());
            for(L v:values)++t[(d?v/C%R:v/C/R)+1];
            partial_sum(t.begin(),t.end(),t.begin());
            vector<U> cursor=t;
            for(L v:values){
                U ar=v/C/R,br=v/C%R;
                endpoints[d][cursor[d?br:ar]++]={rows[d?ar:br],S(v%C),0};
            }
        }
        cerr<<"distinct "<<values.size()<<" at "<<seconds()<<endl;
    }
};
constexpr U W=1024,NB=(R+W-1)/W,WORDS=C/64;
struct Transform {
    const Prefix& p;
#if defined(__aarch64__) && !defined(FREE_SCALAR)
    uint8x16_t gather,recolour;
    explicit Transform(const Prefix& p):p(p),gather(vld1q_u8(p.gather.data())),recolour(vld1q_u8(p.recolour.data())){}
    inline U apply(const Item& t)const{
        auto x=vld1q_u8(reinterpret_cast<const B*>(&t));
        auto b=vqtbl1q_u8(recolour,vqtbl1q_u8(x,gather));
        auto w=vreinterpretq_u8_u32(vdupq_n_u32(0x40100401));
        auto y=vpaddlq_u16(vpaddlq_u8(vmulq_u8(b,w)));
        return rank12(vgetq_lane_u32(y,0)|(vgetq_lane_u32(y,1)<<8)|(vgetq_lane_u32(y,2)<<16));
    }
#elif defined(FREE_SCALAR)
    explicit Transform(const Prefix& p):p(p){}
    inline U apply(const Item& t)const{
        Twelve x;
        for(int i=0;i<12;i++){
            B c=alphabet[1-p.d][t.other[i]];
            x[p.scatter[i]]=digit[ic[p.g][c]-36];
        }
        U k=byPrefix[index12(pack12(x))];require(k<R);return k;
    }
#else
    explicit Transform(const Prefix& p):p(p){}
    inline U apply(const Item& t)const{
        U v=0;for(int i=11;i>=0;i--)v=4*v+p.recolour[t.other[p.gather[i]]];
        return rank12(v);
    }
#endif
};
using Bits=array<L,WORDS>;
#ifdef FAMILY_WAVE_OBSERVE
void observe(int name,U rank,const Bits& x,const Bits& y);
#endif
struct Summary {
    L pairs[2]{},hits[3]{},closed=0,touched=0;
    vector<array<S,3>> counts;
    vector<array<Bits,2>> control;
};
Summary result[24];
int refName[R];
U samples=0;
void scan(int name,const vector<Bank>& banks){
    auto& z=result[name];z.counts.resize(R);z.control.resize(samples);
    vector<vector<U>> bins(NB);
    for(U side=0;side<banks.size();side++){
        auto& source=banks[side];
        for(auto& p:source.left){
            auto& t=source.begin[p.d];
            U r=p.fixed[name],lo=t[r],hi=t[r+1];z.pairs[side]+=hi-lo;
            Transform op(p);
            const auto& mapped=pull[p.w];
            const auto& names=sym[p.g];
            auto& items=source.endpoints[p.d];
            for(U i=lo;i<hi;i++){
                auto& entry=items[i];
                U id=op.apply(entry);
                U k=mapped[names[entry.k]];
                bins[id/W].push_back((id%W)*C+k+side*W*C);
            }
        }
    }
    vector<Bits> bits(2*W);
    for(U n=0;n<NB;n++){
        fill(bits.begin(),bits.end(),Bits{});
        for(U v:bins[n])bits[v/C][(v%C)>>6]|=1ULL<<(v&63);
        for(U j=0;j<W&&n*W+j<R;j++){
            U r=n*W+j;
            auto& x=bits[j];auto& y=bits[W+j];
#ifdef FAMILY_WAVE_OBSERVE
            observe(name,r,x,y);
#endif
            auto& u=z.counts[r];
            int k=refName[r];if(k>=0){z.control[k][0]=x;z.control[k][1]=y;}
            int l=0,m=0,t=0;
            for(U i=0;i<WORDS;i++){
                l+=__builtin_popcountll(x[i]);m+=__builtin_popcountll(y[i]);
                t+=__builtin_popcountll(x[i]|y[i]);
            }
            u={S(l),S(m),S(t)};
            for(int i=0;i<3;i++)z.hits[i]+=u[i];
            z.touched+=t>0;z.closed+=t==C;
        }
    }
}
}
#ifndef FAMILY_WAVE_FREE_LIBRARY
int main(int argc,char** argv)try{
    require(argc==8||argc==9);
    int count=stoi(argv[5]),jobs=stoi(argv[6]);require(count>=1&&count<=24&&jobs>0&&jobs<=4);
    setup(argv[1],argv[2]);init();
    ifstream f(argv[3]);string s;require(bool(f>>s));variants(s,target);
    for(int c=36;c<44;c++)require(std::count(target[0].begin()+36,target[0].end(),c)==3);
    for(int j=36;j<60;j++)require(side[target[0][j]-36]==side[a.goals[0][j]-36]);
    fill_n(refName,R,-1);
    Site view[K];
    do{
        require(samples<64*24);
        variants(s,view);
        for(int j=24;j<60;j++)if(j<36||!side[a.goals[0][j]-36])require(view[0][j]==target[0][j]);
        for(int c=36;c<44;c++)require(std::count(view[0].begin()+36,view[0].end(),c)==3);
        for(int i=0;i<24;i++){
            U r=palette(view[i],1);require(refName[r]<0);refName[r]=samples++;
        }
    }while(f>>s);
    cerr<<"setup "<<seconds()<<endl;
    vector<Bank> banks(argc-7);
    for(int i=7;i<argc;i++){
        Site edge{};auto& t=banks[i-7];
        t.readLeft(argv[i],edge);
        cerr<<"left "<<t.nleft<<" at "<<seconds()<<endl;
        t.readRight(argv[i],edge,jobs);
    }
    double prepared=seconds();
    vector<thread> pool;atomic<int> cursor{0};
    for(int i=0;i<jobs;i++)pool.emplace_back([&]{
        for(;;){int k=cursor.fetch_add(1);if(k>=count)return;scan(k,banks);}
    });
    for(auto& t:pool)t.join();
    Summary total;
    ofstream output(string(argv[4])+".counts",ios::binary),control(string(argv[4])+".check",ios::binary);
    for(int i=0;i<count;i++){
        auto& x=result[i];
        for(int j=0;j<2;j++)total.pairs[j]+=x.pairs[j];
        for(int j=0;j<3;j++)total.hits[j]+=x.hits[j];
        total.closed+=x.closed;total.touched+=x.touched;
        output.write((char*)x.counts.data(),R*6);
        control.write((char*)x.control.data(),samples*2*sizeof(Bits));
    }
    require(output.flush().good()&&control.flush().good());
    cerr<<"names "<<count<<" families "<<count*R<<" pairs "<<total.pairs[0]<<" "<<total.pairs[1]
        <<" hits "<<total.hits[0]<<" "<<total.hits[1]<<" "<<total.hits[2]<<" touched "<<total.touched
        <<" closed "<<total.closed<<" scan "<<seconds()-prepared<<" elapsed "<<seconds()<<endl;
    return 0;
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
#endif
