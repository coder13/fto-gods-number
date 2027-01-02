// Count normalized entries on edge classes by PREPENDING opposite-face blocks.
// This keeps all 81 edge trits and 12 rotations on the right in the quotient.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <unordered_map>
#include <vector>
using namespace std;
using B=uint8_t;using U=uint32_t;using L=uint64_t;
using Edge=array<B,12>;
constexpr U N=246400;
constexpr L centers=369600ULL*369600;
Edge id,gen[16],rot[12];
const U faces[2][4]={{0,1,2,5},{3,4,6,7}};
void check(bool b){if(!b)throw runtime_error("failed check");}
Edge prod(const Edge& p,const Edge& q){
    Edge x;for(U i=0;i<12;i++)x[i]=p[q[i]];return x;
}
L pack(Edge x){
    L h=0;for(auto i:x)h=h*16+i;return h;
}
string name(Edge x){
    string s;for(B i:x)s+="0123456789ab"[i];return s;
}
struct Graph {
    U first[4],axes[4],partner[4];
    vector<Edge> frames[12],reps,trits;
    unordered_map<L,U> index;
    vector<array<U,16>> arcs;
    vector<L> p15,charge;
    Edge norm(Edge e)const{
        U z=find(e.begin(),e.end(),0)-e.begin();
        Edge best;best.fill(255);
        for(auto& r:frames[z]){
            Edge x=prod(e,r);
            for(U f:first){
                // Each minimum occupies the smallest site in its triple.
                U v=gen[f][firstSite[f]],w=gen[f][v],u=firstSite[f];
                if(x[u]<x[v]&&x[u]<x[w])continue;
                if(x[v]<x[w]){B tmp=x[u];x[u]=x[v];x[v]=x[w];x[w]=tmp;}
                else{B tmp=x[u];x[u]=x[w];x[w]=x[v];x[v]=tmp;}
            }
            if(x<best)best=x;
        }
        return best;
    }
    B firstSite[8]{};
    U locate(Edge x)const{return index.at(pack(norm(x)));}
    void build(U side){
        trits={id};
        for(U i=0;i<4;i++){
            U f=first[i]=faces[side][i];U n=trits.size();
            for(U j=0;j<n;j++)for(U m:{f,f+8})trits.push_back(prod(trits[j],gen[m]));
            U a=0;while(a<12&&gen[f][a]==a)a++;
            check(a<12);firstSite[f]=a;
            U matches=0;
            for(U other:faces[1-side])if(prod(gen[f],gen[other])==prod(gen[other],gen[f])){
                axes[i]=other;partner[i]=f;matches++;
            }
            check(matches==1);
        }
        auto f0=find_if(first,first+4,[&](U f){return firstSite[f]==0;});check(f0!=first+4);
        for(auto& r:rot){
            U j=0;
            for(int i=0;i<3;i++){frames[r[j]].push_back(r);j=gen[*f0][j];}
        }
        for(auto& v:frames)check(v.size()==3);
        // The quotient keeps all 972 edge images and uses exactly one
        // representative. Verify the right subgroup on generators.
        unordered_map<L,U> member;
        for(auto& t:trits)for(auto& r:rot){
            Edge e=prod(t,r);check(member.emplace(pack(e),1).second&&norm(e)==norm(id));
        }
        check(member.size()==972);
        for(auto& t:trits)for(auto& r:rot){
            Edge e=prod(t,r);
            for(auto& v:rot)check(member.count(pack(prod(e,v))));
            for(U f:first)check(member.count(pack(prod(e,gen[f]))));
        }
        index.reserve(N*2);reps.reserve(N);arcs.reserve(N);
        auto add=[&](Edge x){
            x=norm(x);
            auto [it,fresh]=index.emplace(pack(x),index.size());
            if(fresh)reps.push_back(x);
            return it->second;
        };
        check(add(id)==0);
        for(U i=0;i<reps.size();i++){
            array<U,16> row;
            for(U m=0;m<16;m++)row[m]=add(prod(gen[m],reps[i]));
            arcs.push_back(row);
        }
        check(reps.size()==N);
        for(U i=0;i<N;i++)for(U m=0;m<16;m++)check(arcs[arcs[i][m]][m^8]==i);
        for(U i=0;i<N;i+=991){
            Edge best=reps[i];
            for(auto& t:trits)for(auto& r:rot){
                Edge e=prod(prod(reps[i],t),r);
                check(best<=e&&norm(e)==best);
            }
        }
    }
    using State=array<L,4>;
    void count(){
        vector<State> a(N),b(N),next(N);
        vector<L> total(N);
        charge.assign(N,0);
        total[0]=1;
        for(U j=0;j<4;j++)for(U m:{axes[j],axes[j]+8})b[arcs[0][m]][j]++;
        L older=0,last=8;
        for(U d=1;d<=15;d++){
            L n=0;
            for(U i=0;i<N;i++){
                L pa=accumulate(a[i].begin(),a[i].end(),L(0)),pb=accumulate(b[i].begin(),b[i].end(),L(0));
                total[i]+=pb;n+=pb;
                for(U j=0;j<4;j++){
                    L single=pb-b[i][j],pair=pa-a[i][j];
                    for(U m:{axes[j],axes[j]+8}){
                        U t=arcs[i][m];
                        next[t][j]+=single;
                        for(U r:{partner[j],partner[j]+8})next[arcs[t][r]][j]+=pair;
                    }
                    for(U r:{partner[j],partner[j]+8})next[arcs[i][r]][j]+=single;
                }
            }
            check(n==last);
            L v=12*(older+last);older=last;last=v;
            if(d==15)p15=total;
            if(d>=12)for(U i=0;i<N;i++)charge[i]+=total[i];
            swap(a,b);swap(b,next);fill(next.begin(),next.end(),State{});
        }
        check(accumulate(p15.begin(),p15.end(),L(0))==29476442778518217ULL);
    }
};
int main()try{
    iota(id.begin(),id.end(),0);
    for(auto& row:gen)cin.read((char*)row.data(),12);
    for(auto& row:rot)cin.read((char*)row.data(),12);
    check(cin.good());
    Graph a,b;
    a.build(0);a.count();b.build(1);b.count();
    for(Graph* p:{&a,&b})cout<<"min "<<*min_element(p->p15.begin(),p->p15.end())<<" max "<<*max_element(p->p15.begin(),p->p15.end())<<endl;
    L best=-1,shortage=0,lowest=-1,capped=0;Edge ext,hard;
    vector<U> seen(N);
    U under=0;
    for(U i=0;i<N;i++)for(auto& t:a.trits){
        auto x=prod(a.reps[i],t);U j=b.locate(x);L n=a.p15[i]+b.p15[j];
        seen[j]++;
        L lim=a.charge[i]/4+b.charge[j]/4;
        if(lim<lowest){lowest=lim;hard=x;}
        capped+=min(centers,lim);
        if(n<best){best=n;ext=x;}
        if(n<centers){shortage+=centers-n;under++;}
    }
    cout<<"min_pair "<<best<<" edge "<<name(ext)<<" under "<<under<<" uncovered "<<shortage<<endl;
    for(U n:seen)check(n==81);
    U i=a.locate(hard),j=b.locate(hard);
    cout<<"least_whole "<<lowest<<" edge "<<name(hard)<<" charge_a "<<a.charge[i]
        <<" charge_b "<<b.charge[j]<<" total_ceiling "<<capped<<endl;
}catch(const exception& ex){cerr<<ex.what()<<endl;return 1;}
