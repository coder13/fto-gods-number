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
    vector<int16_t> source;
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
#ifdef FIRST_ONLY
        source.resize(1<<24,-1);
        for(int i=0;i<N;i++){
            int k=pack(mul(s,cores[i]));
            assert(source[k]==-1);source[k]=i;
        }
#endif
    }
    // Solve s C0 q(a) C1 q(b) C2 q(c) = y at total price in [floor,cap].
    void scan(P x,P y,Triple t,int a,int b,int c,int floor,int cap,vector<Hit>& out){
        if(cap<floor || cap<lo[t[0]]+lo[t[1]]+lo[t[2]]) return;
        calls++;
        y=mul(y,iq[c]);
#ifdef FIRST_ONLY
        // Independent slower method. Solved colors have trivial core stabilizer.
        // Undo both later core actions, then recover the first core directly.
        // Does not use orbit IDs, transporters or the longest-run split.
        assert(x==s);
        for(int dg=lo[t[2]];dg<=11;dg++){
            int high=min(11,cap-dg-lo[t[0]]);
            if(high<lo[t[1]])continue;
            for(int g:bucket[t[2]][dg]){
                P w=mul(mul(y,ic[g]),iq[b]);
                for(int de=lo[t[1]];de<=high;de++){
                    if(dg+de+11<floor)continue;
                    pairs+=bucket[t[1]][de].size();
                    for(int e:bucket[t[1]][de]){
                        int c0=source[pack(mul(mul(w,ic[e]),iq[a]))];
                        if(c0<0)continue;
                        int cost=price[81*c0+t[0]]+dg+de;
                        if(cost>=floor && cost<=cap){out.push_back({{c0,e,g},cost});valid++;}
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
int main(int argc,char**argv){
    auto start=chrono::steady_clock::now();
    auto secs=[&](){return chrono::duration<double>(chrono::steady_clock::now()-start).count();};
    FILE* in=fopen("tables.bin","rb");assert(in);
    for(auto &e:E)e.load(in);assert(fgetc(in)==EOF);fclose(in);
    fprintf(stderr,"load %.3f\n",secs());
    for(int arg=1;arg<argc;arg++){
        string id=argv[arg];
        in=fopen((id+".bin").c_str(),"rb");assert(in);
#ifdef FIRST_ONLY
        FILE* out=fopen((id+".check").c_str(),"w");assert(out);
#else
        FILE* out=fopen((id+".tsv").c_str(),"w");assert(out);
#endif
        int cap=get<Byte>(in);
        P goal[12][2];for(auto &g:goal)for(auto &p:g)p=get<P>(in);
        for(int side=0;side<2;side++){
            auto &L=E[side],&R=E[1-side];
            auto begin=secs();
            int rows=get<int>(in),products=0;
            for(auto &p:E)p.pairs=p.calls=p.valid=0;
            for(int row=0;row<rows;row++){
                int frame=get<Byte>(in);
                auto t=get<Wallet>(in);int i=t[0],j=t[1],k=t[2],l=t[3],m=t[4],n=t[5];
                vector<Hit> left,right;
                P ls=L.s,rs;
                rs=mul(R.s,R.q[i]);
                auto leftscan=[&](int a,int b){L.scan(ls,goal[frame][side],{i,k,m},j,l,n,a,b,left);};
                auto rightscan=[&](int a,int b){R.scan(rs,goal[frame][1-side],{j,l,n},k,m,0,a,b,right);};
                // One of the two three-run prices must be <= floor(cap/2).
                // Extend each side only to the budget surviving its partner.
                int cut=cap/2;
                leftscan(0,cut);rightscan(0,cut);
                auto mind=[&](const vector<Hit>& v){int d=cap+1; for(auto &h:v)d=min(d,h.d);return d;};
                int ml=mind(left),mr=mind(right);
                if(ml>cap && mr>cap) continue;
                leftscan(cut+1,cap-mr);rightscan(cut+1,cap-ml);
                for(auto &a:left)for(auto &b:right)if(a.d+b.d<=cap){
                    products++;
                    fprintf(out,"%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\n",side,frame,a.d+b.d,i,j,k,l,m,n,a.c[0],b.c[0],a.c[1],b.c[1],a.c[2],b.c[2]);
                }
            }
            fprintf(stderr,"%s side %d, %d trit tuples, %d products, %lld pair tests, %lld hits, %.3fs\n",id.c_str(),side,rows,products,L.pairs+R.pairs,L.valid+R.valid,secs()-begin);
        }
        assert(fgetc(in)==EOF);fclose(in);fclose(out);
    }
}
