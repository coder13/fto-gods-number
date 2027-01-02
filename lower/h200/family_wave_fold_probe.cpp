// Endpoint alternatives that survive normalisation of the block boundary.
// Index shorter tails by their edge arrangement modulo B turns.
#define FAMILY_OFFSETS_LIBRARY
#include "family_wave_offsets.cpp"
namespace tailprobe {
using namespace wheel;
struct Edge{L key;U tr;};
Edge align(const Site& p){
    L key=0;U tr=0;
    for(U j=0;j<4;j++){
        U i=24;
        for(;i<36;i++)if(triple[i-24]==j&&digitT[i-24]==0)break;
        require(i<36);
        U k=offset[unit[j]][i],l=offset[unit[j]][k],u=0;
        if(p[k]<p[i]&&p[k]<p[l])u=1;
        else if(p[l]<p[i]&&p[l]<p[k])u=2;
        tr+=unit[j]*u;
        for(U r=0;r<3;r++){
            key=key*16+(p[offset[unit[j]*u][i]]-24);
            u=(u+1)%3;
        }
    }
    return {key,tr};
}
struct Short{Site p;U c,tr,w,n;};
unordered_map<L,vector<Short>> targets;
U opposite[8]={7,6,3,2,5,4,1,0};
bool endA(U w,U n){
    if(!n)return true;
    U f=w&7;
    return find(af,af+4,f)!=af+4&&(n==1||((w>>4)&7)!=opposite[f]);
}
U counts[7],withRule[7],withTwo[7],universal[7];
L pairsSeen[7],retained[7];
ofstream rules;
void probe(Site p,U w,U n){
    auto [key,t]=align(p);
    U c=slice::index.at(head(p));
    if(n&&!(w&15)){
        counts[n]++;
        bool any=false,two=false,free=false;
        auto it=targets.find(key);
        if(it!=targets.end())for(const auto& q:it->second){
            if(q.n>=n)continue;
            pairsSeen[n]++;
            U x=fast(invCore[q.c],c),r=diff[q.tr][t],h=x*T+r;
            auto alt=applyMove(q.p,applyMove(core[x],offset[r]));
            require(equal(p.begin(),p.begin()+36,alt.begin()));
            auto rel=applyMove(inv(p),alt);
            if(!feasible(rel))continue;
            auto good=[&](const auto& side){
                U doubles=0;for(U i:side)if(rel[i]>i&&rel[rel[i]]==i)doubles++;
                return doubles<=4;
            };
            if(!good(multi::ix)||!good(bx))continue;
            any=true;two|=q.n+2<=n;free|=rel==id;
            retained[n]++;
            rules<<hexPath(decode(w))<<" "<<(q.n?hexPath(decode(q.w)):"-")<<" "<<h<<"\n";
        }
        withRule[n]+=any;withTwo[n]+=two;universal[n]+=free;
    }
    if(n<6)targets[key].push_back({p,c,t,w,n});
}
void generate(Site p,U w,U n,U limit){
    if(n==limit){
        if(endA(w,n)&&(n<6||!(w&15)))probe(p,w,n);
        return;
    }
    U mmax=limit==6&&n==5?1:16;
    for(U m=0;m<mmax;m++){
        if(n&&((w&7)==(m&7)||((w&7)==opposite[m&7]&&(w&7)>(m&7))))continue;
        generate(applyMove(p,a.moves[m]),w*16+m,n+1,limit);
    }
}
void run(const string& path){
    rules.open(path);require(bool(rules));
    for(U n=0;n<=6;n++){
        generate(id,1,0,n);
        cout<<"length "<<n<<" endings "<<counts[n]<<" pairs "<<pairsSeen[n]<<" retained "<<retained[n]
            <<" any "<<withRule[n]<<" two "<<withTwo[n]<<" universal "<<universal[n]<<" elapsed "<<now()<<endl;
    }
    rules.close();require(bool(rules));
}
}
int main(int argc,char** argv)try{
    using namespace tailprobe;
    require(argc==4);setup(argv[1],argv[2]);init();prepare();initTr();run(argv[3]);
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
