// Fixed-edge exact union. Partition by B centres; expand only mixed buckets.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <iostream>
#include <map>
#include <vector>
using namespace std;
using P=array<unsigned char,60>;
using Key=array<unsigned char,36>;
using C=array<unsigned char,24>;
C corners(const P& p){C c;copy_n(p.begin(),24,c.begin());return c;}
C inv(const C& p){C r;for(int i=0;i<24;i++)r[p[i]]=i;return r;}
C mul(const C& p,const C& q){C r;for(int i=0;i<24;i++)r[i]=p[q[i]];return r;}
// Encode sorted cycle lengths with a marker at each cumulative length.
unsigned type(const C& p){
    unsigned seen=0,code=0;
    int counts[25]={};
    for(int i=0;i<24;i++)if(!(seen&(1u<<i))){
        int j=i,n=0;
        do{seen|=1u<<j;j=p[j];n++;}while(j!=i);
        counts[n]++;
    }
    for(int j=1;j<=24;j++)for(int n=0;n<counts[j];n++)code=(code<<j)|1;
    return code;
}
#include "global_checker_conjugators.hpp"
struct Offer{int b,w;};
struct Hit{Key rest;int w;};
template<class T> void readin(T& x){cin.read((char*)&x,sizeof x);assert(cin);}
int main(int argc,char**){
    auto begin=chrono::steady_clock::now();
    int n,l;readin(n);readin(l);assert(n==423&&l>0);
    array<unsigned char,12> a,b;readin(a);readin(b);
    vector<P> src(n),tail(l),core(11520);
    vector<unsigned char> len(l),tr(n);
    for(auto &x:src)readin(x);
    for(auto &x:tr)readin(x);
    for(auto &x:tail)readin(x);
    for(auto &x:len)readin(x);
    for(auto &x:core)readin(x);
    vector<int> allowed[7][81];
    for(int d=2;d<=6;d++)for(int t=0;t<81;t++){
        int count;readin(count);assert(count>=0&&count<=11520);
        auto &v=allowed[d][t];v.resize(count);
        for(int &j:v){readin(j);assert(j>=0&&j<11520);}
    }

    vector<int> orbit(n),stabilizer(n);
    vector<vector<C>> aligns(n),transport(n);
    vector<C> sourceAction(n);
    Conjugators group;
    vector<array<unsigned char,81>> budget(core.size());
    if(argc>3){
        group.build(core);
        for(int d=2;d<=6;d++)for(int t=0;t<81;t++)
            for(int j:allowed[d][t])budget[j][t]=d;
    }
    P solved; // Actual input from the native colour model

    readin(solved);assert(cin.peek()==EOF);
    if(argc>1){
        map<C,C> visible;
        for(auto &c:core)visible.emplace(mul(corners(solved),corners(c)),corners(c));
        assert(visible.size()==core.size());
        for(auto &p:tail)assert(visible.count(mul(corners(solved),corners(p))) && visible.at(mul(corners(solved),corners(p)))==corners(p));
        for(auto &p:tail)for(auto j:a)assert(p[j]==tail[0][j]);
        map<uint64_t,int> reps;
        map<int,int> hist;
        for(int i=0;i<n;i++){
            C source=sourceAction[i]=visible.at(corners(src[i]));
            uint64_t low=UINT64_MAX;
            for(const auto &c:core){
                uint64_t k=0;
                for(int j:a){int x=src[i][c[j]]-36;assert(0<=x&&x<8);k=8*k+x;}
                if(k<low){low=k;stabilizer[i]=0;aligns[i].clear();transport[i].clear();}
                if(k==low){stabilizer[i]++;aligns[i].push_back(mul(source,corners(c)));transport[i].push_back(corners(c));}
            }
            orbit[i]=reps.emplace(low,i).first->second;
            hist[stabilizer[i]]++;
        }
        cerr<<"orbit classes "<<reps.size()<<" stabilizers";
        for(auto [s,f]:hist)cerr<<" "<<s<<":"<<f;
        cerr<<"\n";
    }
    map<uint64_t,vector<Offer>> buckets;
    vector<long long> raw(l),first(l),last(l);
    for(int w=0;w<l;w++)for(int i=0;i<n;i++){
        uint64_t key=orbit[i];
        for(auto s:b){
            int x=src[i][tail[w][s]]-36;
            assert(x>=0&&x<8);key=8*key+x;
        }
        buckets[key].push_back({i,w});
        raw[w]+=allowed[len[w]][tr[i]].size();
    }
    auto indexed=chrono::steady_clock::now();
    vector<int> action(l);
    map<array<unsigned char,24>,int> actions;
    for(int w=0;w<l;w++){
        array<unsigned char,24> c;
        copy_n(tail[w].begin(),24,c.begin());
        action[w]=actions.emplace(c,w).first->second;
    }
    vector<Hit> hits;
    long long expanded=0,stable=0,triples=0,duplicates=0,pairwise=0;
    long long shortcut=0, probes=0, accepted=0, resolved=0;
    struct Seen {bool earlier=false,later=false; int natural=0;};
    vector<Seen> marks;
    vector<int> touched;
    for(auto &kv:buckets){
        auto &v=kv.second;
        if(v.front().w==v.back().w){
            // Within one tail all source blocks are disjoint.
            for(auto [i,w]:v){
                auto count=allowed[len[w]][tr[i]].size();
                first[w]+=count;last[w]+=count;stable+=count;
            }
            continue;
        }
        // Align both A palettes to the same minimum. Vary the first
        // transport over its entire fibre. An actual collision forces
        // the relative corner permutations to be conjugate.
        auto separated=[&](){
            for(auto [i,p]:v)for(auto [j,q]:v){
                if(p>=q || (i==j && action[p]==action[q]))continue;
                auto target=type(mul(corners(tail[q]),inv(corners(tail[p]))));
                C left=inv(aligns[j].front());
                for(auto &x:aligns[i])if(type(mul(left,x))==target)return false;
            }
            return true;
        };
        if(argc>2 && separated()){
            map<pair<int,int>,vector<int>> groups;
            for(auto [i,w]:v)groups[{i,action[w]}].push_back(w);
            for(auto &g:groups){
                int i=g.first.first,t=tr[i];
                for(int d=2;d<=6;d++){
                    long long count=allowed[d][t].size();
                    if(d<6)count-=allowed[d+1][t].size();
                    assert(count>=0);
                    if(!count)continue;
                    int lo=l,hi=-1,mult=0;
                    for(int w:g.second)if(len[w]<=d){
                        lo=min(lo,w);hi=max(hi,w);mult+=w!=l-1;
                        shortcut+=count;
                    }
                    if(hi<0)continue;
                    assert(mult>0);
                    first[lo]+=count;last[hi]+=count;
                    triples+=count*(mult>=3);duplicates+=count*(mult-1);
                    pairwise+=count*mult*(mult-1)/2;
                }
            }
            continue;
        }
        if(argc>3){
            // For each offer count its first and last owners. Only
            // actual matched local coordinates need ownership updates.
            marks.resize(v.size()*core.size());
            touched.clear();
            for(int z=0;z<int(v.size());z++){
                int i=v[z].b,p=v[z].w;
                int amount=allowed[len[p]][tr[i]].size();
                first[p]+=amount;last[p]+=amount;resolved+=amount;
                for(int y=z+1;y<int(v.size());y++){
                    int j=v[y].b,q=v[y].w;if(p==q)continue;
                    auto record=[&](int x1,int x2){
                            if(argc>4){
                                for(int s=0;s<60;s++)
                                    assert(src[i][core[x1][tail[p][s]]]==src[j][core[x2][tail[q][s]]]);
                            }
                            accepted++;
                            int k1=z*11520+x1,k2=y*11520+x2;
                            auto &a=marks[k1];auto &b=marks[k2];
                            if(!a.later&&!a.earlier)touched.push_back(k1);
                            if(!b.later&&!b.earlier)touched.push_back(k2);
                            if(!a.later){last[p]--;a.later=true;}
                            if(!b.earlier){first[q]--;b.earlier=true;duplicates+=q!=l-1;}
                            if(q!=l-1){pairwise++;a.natural++;}
                    };
                    // Same action on corners implies c=d for identical
                    // sources. Intersect their nested radius lists directly.
                    if(i==j && action[p]==action[q]){
                        for(int x:allowed[max(len[p],len[q])][tr[i]]){
                            probes++;record(x,x);
                        }
                        continue;
                    }
                    C R=mul(corners(tail[q]),inv(corners(tail[p])));
                    int r=group.id.at(R);
                    C left=inv(aligns[j].front());
                    // The visible corner forces d = S_j^-1 S_i c R^-1.
                    // Scan the smaller affordable set if the centralizer
                    // product is larger. Check the A palette explicitly.
                    auto &xs=allowed[len[p]][tr[i]];
                    auto &ys=allowed[len[q]][tr[j]];
                    if(min(xs.size(),ys.size()) < aligns[i].size()*group.center[group.cls[r]].size()){
                        bool flip=xs.size()>ys.size();
                        int u=flip?j:i,vv=flip?i:j;
                        C L=mul(inv(sourceAction[vv]),sourceAction[u]);
                        C T=flip?R:inv(R);
                        for(int x:flip?ys:xs){
                            probes++;
                            int b2=group.id.at(mul(mul(L,corners(core[x])),T));
                            if(budget[b2][tr[vv]]<len[flip?p:q])continue;
                            bool same=true;
                            for(int site:a)if(src[u][core[x][site]]!=src[vv][core[b2][site]]){same=false;break;}
                            if(same)record(flip?b2:x,flip?x:b2);
                        }
                        continue;
                    }
                    for(int m=0;m<int(aligns[i].size());m++){
                        int d=group.id.at(mul(left,aligns[i][m]));
                        if(group.cls[r]!=group.cls[d])continue;
                        C a1=mul(transport[i][m],group.to[d]);
                        C a2=mul(transport[j][0],group.to[d]);
                        for(auto &c:group.center[group.cls[r]]){
                            probes++;
                            C b1=mul(c,group.back[r]);
                            int x1=group.id.at(mul(a1,b1));
                            if(budget[x1][tr[i]]<len[p])continue;
                            int x2=group.id.at(mul(a2,b1));
                            if(budget[x2][tr[j]]<len[q])continue;
                            record(x1,x2);
                        }
                    }
                }
            }
            for(int k:touched){
                auto &a=marks[k];triples+=!a.earlier&&a.natural>=2;a={};
            }
            continue;
        }
        hits.clear();
        for(auto [i,w]:v)for(int j:allowed[len[w]][tr[i]]){
            auto &x=src[i];auto &c=core[j];auto &p=tail[w];
            Hit out;out.w=w;
            for(int m=0;m<24;m++)out.rest[m]=x[c[p[m]]];
            for(int m=0;m<12;m++)out.rest[24+m]=x[c[p[a[m]]]];
            hits.push_back(out);
        }
        expanded+=hits.size();
        sort(hits.begin(),hits.end(),[](const Hit &x,const Hit &y){
            return x.rest!=y.rest?x.rest<y.rest:x.w<y.w;
        });
        for(size_t j=0,k;j<hits.size();j=k){
            for(k=j+1;k<hits.size()&&hits[j].rest==hits[k].rest;k++)
                assert(hits[k-1].w<hits[k].w);
            first[hits[j].w]++;last[hits[k-1].w]++;
            long long count=k-j-(hits[k-1].w==l-1);
            assert(count>0);
            triples+=count>=3;duplicates+=count-1;
            pairwise+=count*(count-1)/2;
        }
    }
    auto end=chrono::steady_clock::now();
    if(argc>3)cerr<<"classes "<<group.center.size()<<" residual offers "<<resolved<<" probes "<<probes<<" accepted "<<accepted<<"\n";
    cerr<<"buckets "<<buckets.size()<<" single "<<stable<<" shortcut "<<shortcut<<" expanded "<<expanded<<" duplicates "<<duplicates
        <<" pairwise "<<pairwise<<" triple-or-more "<<triples<<" index "<<chrono::duration<double>(indexed-begin).count()
        <<" merge "<<chrono::duration<double>(end-indexed).count()<<"\n";
    for(int i=0;i<l;i++)cout<<raw[i]<<" "<<first[i]<<" "<<last[i]<<"\n";
}
