// Checkerboard balls for many endpoints with the same edge permutation.
// Relative shifts have zero edge trits. Preserve complete joint misses.
#define FAMILY_WAVE_COLOUR_AUDIT_LIBRARY
#include "family_wave_colour_audit.cpp"
#if defined(__aarch64__)
#include <arm_neon.h>
#endif
#include <atomic>
#include <map>
#include <numeric>
#include <thread>
#include <unordered_map>
namespace slice {
using U=uint32_t;using L=uint64_t;using S=uint16_t;
constexpr U T=81,H=T*C,Len=2489;
constexpr array<int,4> faces={3,4,6,7};
constexpr array<U,4> unit={1,3,9,27};
const auto start=chrono::steady_clock::now();
double now(){return chrono::duration<double>(chrono::steady_clock::now()-start).count();}
Site id,core[C],back[C];
map<Row<24>,U> index;
array<U,8> arc[C];
array<U,8> nextT[T];
Row<24> head(const Site& s){
    Row<24> v;copy_n(s.begin(),24,v.begin());return v;
}
L hashCorners(const Site& s){
    L h=0;for(U j=0;j<24;j+=4)h=(h<<6)+8*s[j]+s[j+1];return h;
}
unordered_map<L,U> display;
U findCore(const Site& x){
    U i=display.at(hashCorners(x));
    require(equal(x.begin(),x.begin()+24,a.goals[0].begin())==(i==0));
    return i;
}
U invCore[C];
U compose(U x,U y){
    Row<24> v;for(U j=0;j<24;j++)v[j]=core[x][core[y][j]];
    return index.at(v);
}
B cost[H];
vector<U> tail[T],miss,far;
U parent[H];B via[H];
void init(){
    for(auto& m:a.moves)for(int j=36;j<60;j++){
        auto side=[](int k){return find(faces.begin(),faces.end(),k-36)!=faces.end();};
        require(m[j]>=36&&m[j]<60&&side(a.goals[0][m[j]])==side(a.goals[0][j]));
    }
    for(auto& g:a.goals)for(int j=36;j<60;j++){
        auto side=[](int k){return find(faces.begin(),faces.end(),k-36)!=faces.end();};
        require(side(g[j])==side(a.goals[0][j]));
    }
    iota(id.begin(),id.end(),0);
    core[0]=id;index[head(id)]=0;
    for(U i=0;i<index.size();i++){
        require(i<C);
        for(U j=0;j<8;j++){
            int m=faces[j%4]+8*(j/4);
            Site x=applyMove(core[i],a.moves[m]);
            for(U k=24;k<60;k++)if(k<36||find(faces.begin(),faces.end(),int((k-36)/3))!=faces.end())x[k]=k;
            auto [it,fresh]=index.emplace(head(x),index.size());
            U k=it->second;require(k<C);
            if(fresh)core[k]=x;
            require(core[k]==x);arc[i][j]=k;
        }
    }
    require(index.size()==C);
    for(U i=0;i<C;i++){
        back[i]=inv(core[i]);invCore[i]=index.at(head(back[i]));require(core[invCore[i]]==back[i]);
        require(display.emplace(hashCorners(applyMove(a.goals[0],core[i])),i).second);
    }
    Site trit[T];trit[0]=id;
    for(U i=0;i<T;i++)for(U j=0;j<8;j++){
        U f=unit[j%4],v=(i/f)%3;
        U k=i-v*f+((v+1+j/4)%3)*f;
        nextT[i][j]=k;
        if(i<f&&j<4){
            Site t=applyMove(a.moves[faces[j]],back[arc[0][j]]);
            trit[k]=applyMove(trit[i],t);trit[k+f]=applyMove(trit[k],t);
        }
    }
    vector<U> queue{0};
    fill_n(cost,H,255);cost[0]=0;
    for(U i=0;i<queue.size();i++){
        U x=queue[i];
        for(U m=0;m<8;m++){
            U y=T*arc[x/T][m]+nextT[x%T][m];
            if(cost[y]==255){parent[y]=x;via[y]=m;cost[y]=cost[x]+1;queue.push_back(y);}
        }
    }
    require(queue.size()==H);
    array<U,12> freq{};
    for(U x=0;x<H;x++){
        require(cost[x]<12);freq[cost[x]]++;
        if(cost[x]>9){tail[x%T].push_back(x/T);miss.push_back(x);}
        if(cost[x]==11)far.push_back(x);
        if(!x)continue;
        U p=parent[x],m=via[x];
        auto site=applyMove(core[x/T],trit[x%T]);
        require(site==applyMove(applyMove(core[p/T],trit[p%T]),a.moves[faces[m%4]+8*(m/4)]));
    }
    require(freq==array<U,12>{1,8,48,288,1728,9896,51808,220111,480467,166276,2457,32});
    require(miss.size()==Len);
}
// Key is the pair of named centre rows after undoing the B core.
// Its 48 bits, 14 bits of core id and 2 cost bits fit in one integer.
L entry(const Site& s,U depth){
    U i=findCore(s);
    L key=0;
    constexpr B digit[8]={0,1,2,0,1,3,2,3};
    for(U j=36;j<60;j++)key=4*key+digit[s[back[i][j]]-36];
    return (key<<16)|(i<<2)|(depth<=12?0:depth-12);
}
// The last eight stickers of a physical state need a fifth lookup table.
// High bits in an out-of-range table index return zero.
#if defined(__aarch64__)
template<size_t N> Row<N> gather(const Row<N>& x,const Row<N>& map){
    static_assert(N==60||N==72);
    uint8x16x4_t table;
    for(int i=0;i<3;i++)table.val[i]=vld1q_u8(x.data()+16*i);
    if constexpr(N==60)table.val[3]=vextq_u8(vld1q_u8(x.data()+44),vdupq_n_u8(0),4);
    else table.val[3]=vld1q_u8(x.data()+48);
    Row<N> out;
    auto get=[&](int i){
        auto ids=vld1q_u8(map.data()+i);
        auto r=vqtbl4q_u8(table,ids);
        if constexpr(N==72){
            auto tail=vcombine_u8(vld1_u8(x.data()+64),vdup_n_u8(0));
            r=vqtbx1q_u8(r,tail,vsubq_u8(ids,vdupq_n_u8(64)));
        }
        vst1q_u8(out.data()+i,r);
    };
    get(0);get(16);get(32);if constexpr(N==72)get(48);
    get(N-16);
    return out;
}
template<size_t N> Row<N> simdStart(const Model<N>& model,const Triples<N>& triples,int r,const string& w){
    int n=w.size(),rem=n%3;
    auto part=[&](int j){return int(w[j])*256+int(w[j+1])*16+int(w[j+2]);};
    auto x=model.goals[r];
    for(int j=n;j>rem;j-=3)x=gather(x,triples.rev[part(j-3)]);
    for(int j=rem-1;j>=0;j--)x=gather(x,model.moves[w[j]^8]);
    auto y=x;
    for(int j=0;j<rem;j++)y=gather(y,model.moves[int(w[j])]);
    for(int j=rem;j<n;j+=3)y=gather(y,triples.fwd[part(j)]);
    require(y==model.goals[r]);
    return x;
}
#endif
vector<L> read(const string& path,int workers,int extra,Site& edge,bool useSimd,U charge=0,int last=-1){
    require(extra<16&&last<16);
    U more=charge+(extra>=0)+(last>=0);
    require(more<=2);
    ifstream f(path,ios::binary);require(f.good());
    f.seekg(0,ios::end);auto len=f.tellg();require(len>0&&len%8==0&&len<(1LL<<30));
    f.seekg(0);vector<L> data(len/8);require(bool(f.read((char*)data.data(),len)));
    auto replay=[&](L token){
        int n=token>>60;require(n<=13);
        int r=frame(token,n);
        string w;
        if(last>=0)w.push_back(last^8);
        if(extra>=0)w.push_back(extra^8);
        for(int i=0;i<n;i++)w.push_back(((token>>(4*i))&15)^8);
#if defined(__aarch64__)
        if(useSimd){
            auto s=simdStart(a,native,r,w);
            require(s==projection.project(simdStart(b,stickers,r,w)));
            return s;
        }
#endif
        auto s=native.start(a,r,w);
        require(s==projection.project(stickers.start(b,r,w)));
        return s;
    };
    edge=replay(data.front());
    atomic<U> cursor{0};vector<thread> pool;
    vector<exception_ptr> errors(workers);
    for(int i=0;i<workers;i++)pool.emplace_back([&,i]{
        try{
            for(;;){
                U k=cursor.fetch_add(4096);if(k>=data.size())break;
                for(U j=k;j<min<U>(k+4096,data.size());j++){
                    auto x=replay(data[j]);
                    require(equal(x.begin()+24,x.begin()+36,edge.begin()+24));
                    data[j]=entry(x,(data[j]>>60)+more);
                }
            }
        }catch(...){errors[i]=current_exception();}
    });
    for(auto& t:pool)t.join();
    for(auto e:errors)if(e)rethrow_exception(e);
    return data;
}
struct Point {U c,r;};
using Batch=vector<Point>;
vector<Batch> batches;
void group(vector<L>& data){
    sort(data.begin(),data.end());
    auto end=unique(data.begin(),data.end(),[](L x,L y){return x/4==y/4;});
    L starts=end-data.begin(),shorter=0,one[3]{},multi=0,largest=0;
    for(auto it=data.begin();it<end;){
        auto j=it;
        bool shortPath=false;
        while(j<end&&*j>>16==*it>>16){shortPath|=(*j%4==0);++j;}
        if(shortPath)shorter++;
        else if(j-it==1)one[*it%4]++;
        else{
            Batch anchors;
            for(auto k=it;k!=j;k++)anchors.push_back({U((*k>>2)%16384),U(11-*k%4)});
            stable_sort(anchors.begin(),anchors.end(),[](auto x,auto y){return x.r>y.r;});
            multi+=anchors.size();largest=max<L>(largest,anchors.size());
            batches.push_back(std::move(anchors));
        }
        it=j;
    }
    cout<<"paths "<<data.size()<<" starts "<<starts<<" short "<<shorter<<" single10 "<<one[1]<<" single9 "<<one[2]
        <<" multiple "<<batches.size()<<" anchors "<<multi<<" largest "<<largest<<endl;
}
}
namespace slice {
S rankTable[12*12*12*12*12];
B digit[5][24];
U fast(U x,U y){
    U k=0;
    for(int i=0;i<5;i++)k=12*k+digit[i][core[x][core[y][4*i]]];
    return rankTable[k];
}
void prepare(){
    fill_n(rankTable,size(rankTable),C);
    for(int i=0;i<5;i++){
        fill_n(digit[i],24,255);
        U n=0;
        for(U j=0;j<C;j++){
            auto& b=digit[i][core[j][4*i]];
            if(b==255)b=n++;
        }
        require(n==12);
    }
    for(U j=0;j<C;j++){
        U k=0;
        for(int i=0;i<5;i++)k=12*k+digit[i][core[j][4*i]];
        require(rankTable[k]==C);rankTable[k]=j;
    }
    for(U i=0;i<C;i++)for(int j=0;j<8;j++)
        require(fast(i,arc[0][j])==arc[i][j]);
}
using Left=vector<U>;
Left keep[2][2][C];
void compile(){
    L count=0;
    for(U t=0;t<T;t++)for(U x:tail[t])for(U y:tail[t]){
        U d=fast(y,invCore[x]);require(fast(d,x)==y);
        U a=T*x+t,b=T*y+t;
        for(int i=0;i<cost[a]-9;i++)for(int j=0;j<cost[b]-9;j++)keep[i][j][d].push_back(a);
        count++;
    }
    for(auto& row:keep)for(auto& pair:row)for(auto& v:pair)sort(v.begin(),v.end());
    cout<<"products "<<count;
    for(auto& row:keep)for(auto& pair:row){
        L n=0,closed=0;
        for(auto& v:pair){n+=v.size();closed+=v.empty();}
        cout<<" table "<<n<<" disjoint "<<closed;
    }
    cout<<endl;
}
struct Results {
    L probes=0;
    vector<U> gaps,ends;
    void scan(bool table){
        ends.push_back(0);
        for(auto& g:batches){
            U d=fast(invCore[g[1].c],g[0].c);
            if(table){
                auto& a=keep[g[0].r-9][g[1].r-9][d];
                gaps.insert(gaps.end(),a.begin(),a.end());
            }else{
                for(U x:(g[0].r==9?miss:far)){
                    probes++;
                    if(cost[T*fast(d,x/T)+x%T]>g[1].r)gaps.push_back(x);
                }
            }
            for(U j=2;j<g.size()&&gaps.size()>ends.back();j++){
                U z=fast(invCore[g[j].c],g[0].c);
                U n=ends.back();
                for(U k=n;k<gaps.size();k++){
                    U x=gaps[k];probes++;
                    if(cost[T*fast(z,x/T)+x%T]>g[j].r)gaps[n++]=x;
                }
                gaps.resize(n);
            }
            require(gaps.size()<UINT32_MAX);
            ends.push_back(gaps.size());
        }
    }
};
// Reference method used in upper/key_thirteen.hpp, retaining all edge
// differences. Check every zero-trit list and the number of empty rows.
void general(){
    double t=now();
    U diff[T][T]{};
    for(U x=0;x<T;x++)for(U y=0;y<T;y++)for(U f:unit)
        diff[x][y]+=f*((x/f%3+3-y/f%3)%3);
    vector<vector<S>> rows(H);
    for(S i=0;i<miss.size();i++){
        U x=miss[i];
        for(U y:miss)rows[T*fast(y/T,invCore[x/T])+diff[y%T][x%T]].push_back(i);
    }
    double elapsed=now()-t;
    for(U i=0;i<C;i++){
        Left l;for(S j:rows[i*T])l.push_back(miss[j]);
        require(l==keep[0][0][i]);
    }
    require(count_if(rows.begin(),rows.end(),[](auto& r){return r.empty();})==63732);
    cout<<"general_products "<<miss.size()*miss.size()<<" general_s "<<elapsed<<endl;
}
void measure(bool audit){
    double t=now();prepare();double ready=now();compile();
    double cached=now();Results indexed;indexed.scan(true);
    double fastEnd=now();
    cout<<"rank_s "<<ready-t<<" compile_s "<<cached-ready<<" indexed_s "<<fastEnd-cached<<endl;
    if(audit){
    general();
    double oracle=now();Results scalar;scalar.scan(false);double end=now();
    require(scalar.gaps==indexed.gaps&&scalar.ends==indexed.ends);
    cout<<"indexed_probes "<<indexed.probes<<" scalar_probes "<<scalar.probes<<" scalar_s "<<end-oracle<<endl;
    }
    L cnt[3]{},closed[3]{},two[3]{},gaps[3]{},gain[3]{};
    vector<U> use(C);
    for(U i=0;i<batches.size();i++){
        auto& g=batches[i];U z=g[0].r+g[1].r-18;
        U d=fast(invCore[g[1].c],g[0].c);
        require(d==compose(invCore[g[1].c],g[0].c));use[d]++;
        U n=indexed.ends[i+1]-indexed.ends[i];
        cnt[z]++;closed[z]+=!n;gaps[z]+=n;
        two[z]+=keep[g[0].r-9][g[1].r-9][d].empty();
        gain[z]+=(z?32:Len)-n;
    }
    cout<<"deltas "<<count_if(use.begin(),use.end(),[](U n){return n>0;})<<endl;
    for(int i=0;i<3;i++){
        cout<<"class "<<i<<" blocks "<<cnt[i]<<" pair "<<two[i]<<" closed "<<closed[i]
            <<" misses "<<gaps[i]<<" added "<<gain[i]<<endl;
    }
}
}
#ifndef FAMILY_SLICE_LIBRARY
int main(int argc,char** argv)try{
    using namespace slice;
    require(argc==7);
    int jobs=stoi(argv[4]),extra=stoi(argv[5]);
    require(jobs>0&&jobs<=4&&extra>=-1&&extra<16);
    setup(argv[1],argv[2]);init();
    double prep=now();Site edge;
    int mode=stoi(argv[6]);require(mode>=0&&mode<4);
    bool audit=mode>0,vectorFirst=mode!=2;
    auto data=read(argv[3],jobs,extra,edge,vectorFirst);double initial=now();
    if(audit){
        Site alt;
        auto scalar=read(argv[3],jobs,extra,alt,!vectorFirst);
        require(scalar==data&&edge==alt);
    }
    double checked=now();
    double scan=now();group(data);vector<L>().swap(data);
    cout<<"init "<<prep<<" first "<<initial-prep<<" check "<<checked-initial<<" group "<<now()-scan<<endl;
    measure(audit);
    return 0;
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
#endif
