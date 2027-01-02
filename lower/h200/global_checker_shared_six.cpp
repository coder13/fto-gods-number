// Adapted Project transporter join from the independent six-run review (family-here/join.cpp).
// Cost-directed join over fixed edge trits. Inputs are local tables produced
// by prepare.py. Build with assertions and no external -DNDEBUG flag.
#ifdef NDEBUG
#error This research checker requires assertions.
#endif
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
using Byte=uint8_t;
using P=array<Byte,12>;
using Triple=array<int,3>;
using Wallet=array<Byte,6>;
template<class T> T get(FILE* f){
    T a; assert(fread(&a, sizeof(a), 1, f)==1); return a;
}
P mul(const P &p,const P &q){ P y; for(int i=0;i<12;i++) y[i]=p[q[i]];return y; }
P inv(const P &p){P q;for(int i=0;i<12;i++) q[p[i]]=i;return q;}
int pack(const P &p){int k=0;for(int i=0;i<12;i++)k|=p[i]<<(2*i);return k;}
uint64_t key(const P &p){uint64_t k=0;for(int i=0;i<12;i++)k=(k<<4)|p[i];return k;}
struct ID {uint16_t orbit,transport;};
struct Hit {Triple c;int d;};
struct Project {
    static const int N=11520;
    array<Byte,N*81> price;
    array<P,N> cores,ic;
    array<P,81> q,iq;
    P s;
    unordered_map<uint64_t,int> index;
    vector<vector<P>> stab;
    vector<ID> label;
    vector<int> bucket[81][12];
    int lo[81];
    long long pairs=0,calls=0,valid=0;
    void load(FILE* in){
        assert(fread(price.data(),price.size(),1,in)==1);
        assert(fread(cores.data(),sizeof(cores),1,in)==1);
        assert(fread(q.data(),sizeof(q),1,in)==1);
        s=get<P>(in);
        stab.resize(get<int>(in));
        for(auto &row:stab){row.resize(get<int>(in));for(auto &p:row)p=get<P>(in);}
        label.resize(1<<24,ID{65535,65535});
        for(int i=0;i<369600;i++){
            auto z=get<unsigned>(in); auto e=get<ID>(in);
            assert(z<label.size() && e.orbit<stab.size() && e.transport<N && label[z].orbit==65535);
            label[z]=e;
        }
        for(int j=0;j<81;j++) {iq[j]=inv(q[j]);lo[j]=12;}
        for(int i=0;i<N;i++){
            index.emplace(key(cores[i]),i);
            ic[i]=inv(cores[i]);
            for(int j=0;j<81;j++){
                int d=price[i*81+j];assert(d<12);
                bucket[j][d].push_back(i);lo[j]=min(lo[j],d);
            }
        }
        assert(index.size()==N);

    }
    // Solve s C0 q(a) C1 q(b) C2 q(c) = y at total price in [floor,cap].
    void scan(P x,P y,Triple t,int a,int b,int c,int floor,int cap,vector<Hit>& out){
        if(cap<floor || cap<lo[t[0]]+lo[t[1]]+lo[t[2]]) return;
        calls++;
        y=mul(y,iq[c]);
#ifdef FIRST_ONLY
        // Independent slower method, preserving all first-core collisions.
        // Undo both later core actions, then recover the first core directly.
        // Does not use orbit IDs, transporters or the longest-run split.
        unordered_map<int,vector<int>> direct;
        for(int v=0;v<N;v++) direct[pack(mul(x,cores[v]))].push_back(v);
        for(int dg=lo[t[2]];dg<=11;dg++){
            int high=min(11,cap-dg-lo[t[0]]);
            if(high<lo[t[1]])continue;
            for(int g:bucket[t[2]][dg]){
                P w=mul(mul(y,ic[g]),iq[b]);
                for(int de=lo[t[1]];de<=high;de++){
                    if(dg+de+11<floor)continue;
                    pairs+=bucket[t[1]][de].size();
                    for(int e:bucket[t[1]][de]){
                        auto it=direct.find(pack(mul(mul(w,ic[e]),iq[a])));
                        if(it==direct.end())continue;
                        for(int c0:it->second){
                            int cost=price[81*c0+t[0]]+dg+de;
                            if(cost>=floor && cost<=cap){out.push_back({{c0,e,g},cost});valid++;}
                        }
                    }
                }
            }
        }
#else
        for(int h=0;h<3;h++){
            // h is the first run of maximum cost. Enumerate only the two others.
            int i=h==0?2:0, j=h==1?2:1;
            for(int di=lo[t[i]];di<=11;di++){
                auto &bi=bucket[t[i]][di];if(bi.empty())continue;
                for(int dj=lo[t[j]];dj<=11;dj++){
                    int lower=max({floor-di-dj,di+(i<h),dj+(j<h),lo[t[h]]});
                    int upper=min(11,cap-di-dj);
                    if(lower>upper)continue;
                    auto &bj=bucket[t[j]][dj];if(bj.empty())continue;
                    pairs+=(long long)bi.size()*bj.size();
                    for(int ci:bi){
                        P pre=x,post=y;
                        if(h==0)post=mul(mul(y,ic[ci]),iq[b]);
                        else pre=mul(mul(x,cores[ci]),q[a]);
                        for(int cj:bj){
                            P z=pre,w=post;
                            if(h==2) z=mul(mul(pre,cores[cj]),q[b]);
                            else w=mul(mul(post,ic[cj]),iq[h==1?b:a]);
                            auto m=label[pack(z)],n=label[pack(w)];
                            assert(m.orbit!=65535 && n.orbit!=65535);
                            if(m.orbit!=n.orbit) continue;
                            for(auto &k:stab[m.orbit]){
                                auto mid=mul(mul(ic[m.transport],k),cores[n.transport]);
                                int ch=index.at(key(mid)),dh=price[ch*81+t[h]];
                                if(dh<lower || dh>upper)continue;
                                Triple path;path[i]=ci;path[j]=cj;path[h]=ch;
                                out.push_back({path,di+dj+dh});
                                valid++;
                            }
                        }
                    }
                }
            }
        }
#endif
    }
} E[2];
using C=array<Byte,24>;
C cmul(const C &a,const C &b){ C c;for(int i=0;i<24;i++)c[i]=a[b[i]];return c; }
string visible(const C &p,const C &c){string s(24,' ');for(int i=0;i<24;i++)s[i]=c[p[i]];return s;}
int main(int argc,char**argv){
    assert(argc==3 || argc==4);
    auto start=chrono::steady_clock::now();
    auto secs=[&](){return chrono::duration<double>(chrono::steady_clock::now()-start).count();};
    FILE *in=fopen(argv[1],"rb");assert(in);
    for(auto &e:E)e.load(in);assert(fgetc(in)==EOF);fclose(in);
    FILE *f=fopen(argv[2],"rb");assert(f);
    P goal=get<P>(f);
    int nq=get<int>(f),nt=get<int>(f);
    vector<P> goals(nq);for(auto &g:goals)g=get<P>(f);
    vector<Wallet> ts(nt);for(auto &t:ts)t=get<Wallet>(f);
    C solved=get<C>(f);
    array<vector<C>,2> corners;
    for(auto &row:corners){row.resize(Project::N);for(auto &c:row)c=get<C>(f);}
    assert(fgetc(f)==EOF);fclose(f);
    unordered_map<string,int> ids;
    for(int i=0;i<Project::N;i++) assert(ids.emplace(visible(corners[0][i],solved),i).second);
    // The IDs here are core indices, not sorted visible-corner indices.
    auto &L=E[0],&R=E[1];
#ifdef FIRST_ONLY
    int selected=argc==4?atoi(argv[3]):0;
    assert(selected>=0 && selected<nq);
    goals[0]=goals[selected];nq=1;
    FILE *out=fopen("reference.tsv","w");assert(out);
#else
    FILE *out=fopen("shared-six.tsv","w");assert(out);
#endif
    struct Best {int d=255,t=-1;Triple a{},b{};};
    vector<vector<Best>> best(nq,vector<Best>(Project::N));
    long long fixedHits=0,queries=0,products=0,used=0;
    double fixedSeconds=0,querySeconds=0;
    for(int ti=0;ti<nt;ti++){
        auto t=ts[ti];int i=t[0],j=t[1],k=t[2],l=t[3],m=t[4],n=t[5];
        vector<Hit> left;
        auto mark=secs();
        L.scan(L.s,goal,{i,k,m},j,l,n,0,11,left);
        fixedSeconds+=secs()-mark;
        auto mind=[](const vector<Hit>& v){int d=24;for(auto &h:v)d=min(d,h.d);return d;};
        int ml=mind(left);
        vector<vector<Hit>> rights(nq);
        int maxLeft=-1;
        for(int qi=0;qi<nq;qi++){
            mark=secs();
            R.scan(mul(R.s,R.q[i]),goals[qi],{j,l,n},k,m,0,0,11,rights[qi]);
            int mr=mind(rights[qi]);
            if(mr<=23)maxLeft=max(maxLeft,23-mr);
            if(ml<=23)R.scan(mul(R.s,R.q[i]),goals[qi],{j,l,n},k,m,0,12,23-ml,rights[qi]);
            querySeconds+=secs()-mark;queries++;
        }
        mark=secs();
        if(maxLeft>=12)L.scan(L.s,goal,{i,k,m},j,l,n,12,maxLeft,left);
        fixedSeconds+=secs()-mark;
        if(left.empty())continue;
        used++;fixedHits+=left.size();
        for(int qi=0;qi<nq;qi++){
            for(auto &a:left)for(auto &b:rights[qi]){
                if(a.d+b.d>23)continue;
                products++;
                C c=corners[0][a.c[0]];
                c=cmul(c,corners[1][b.c[0]]);
                c=cmul(c,corners[0][a.c[1]]);
                c=cmul(c,corners[1][b.c[1]]);
                c=cmul(c,corners[0][a.c[2]]);
                c=cmul(c,corners[1][b.c[2]]);
                auto it=ids.find(visible(c,solved));assert(it!=ids.end());
                auto &v=best[qi][it->second];
                if(a.d+b.d<v.d){v.d=a.d+b.d;v.t=ti;v.a=a.c;v.b=b.c;}
            }
        }
    }
    for(int qi=0;qi<nq;qi++)for(int ci=0;ci<Project::N;ci++){
        auto &v=best[qi][ci];if(v.t<0)continue;
        fprintf(out,"%d\t%d\t%d\t%d",qi,ci,v.d,v.t);
        for(int j=0;j<3;j++)fprintf(out,"\t%d\t%d",v.a[j],v.b[j]);
        fprintf(out,"\n");
    }
    fclose(out);
    fprintf(stderr,"tuples=%d used=%lld fixed_hits=%lld queries=%lld products=%lld fixed=%.6f query=%.6f total=%.6f pairs=%lld\n",
        nt,used,fixedHits,queries,products,fixedSeconds,querySeconds,secs(),L.pairs+R.pairs);
}
