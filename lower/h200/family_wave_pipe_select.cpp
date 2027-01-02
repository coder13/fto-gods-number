// Preselect unseen test lists by factor count, before evaluating any hits.
#define FAMILY_WAVE_MANY_LIBRARY
#include "family_wave_many.cpp"
#include <random>
namespace sampling {
using namespace many;
struct Row{L n;U id;};
vector<U> slices(U id){
    vector<U> result;
    for(U m:{0,1,2,5,8,9,10,13}){
        State p=moves[m];
        for(U tr=0;tr<81;tr++){
            State q=p;U t=tr;
            for(U f:{3,4,6,7}){
                for(U j=0;j<t%3;j++)q=mul(q,moves[f]);
                t/=3;
            }
            Edge x;for(int j=0;j<12;j++)x[j]=edges[id][q[24+j]-24];
            result.push_back(edgeId.at(edgeCode(canonical(x).first)));
        }
    }
    return result;
}
L countPaths(U id){
    L n=0;pathsFor(id,5,[&](const Part& t){n+=ball[t.e].size();});return n;
}
void choose(){
    ofstream list("cases"),pool("pool"),proof("slices");
    set<U> used,seen;
    auto add=[&](Row r,string label){
        if(r.n>32000000)return false;
        auto v=slices(r.id);
        // Require at least 72 fresh, asymmetric edges per lane. Charge
        // no coverage at all for the other slices in the throughput test.
        auto temp=used;
        for(U j=0;j<8;j++){
            U fresh=0;
            for(U k=0;k<81;k++){
                U e=v[81*j+k];fresh+=temp.insert(e).second&&orderH[e]==1;
            }
            if(fresh<72)return false;
        }
        U shortOrbits=0;
        for(auto e:v){used.insert(e);shortOrbits+=orderH[e]!=1;proof<<r.id<<" "<<e<<" "<<int(orderH[e])<<"\n";}
        list<<r.id<<" "<<r.n<<" "<<int(orderH[r.id])<<" "<<label<<" "<<shortOrbits<<endl;
        return true;
    };
    for(U id:{248862,99549}){
        seen.insert(id);check(add({countPaths(id),id},"control"),"control");
    }
    mt19937 rng(241130);
    vector<Row> rows[2];
    while(rows[0].size()<72||rows[1].size()<30){
        U id=rng()%N;
        if(!seen.insert(id).second||orderH[id]>2)continue;
        U sym=orderH[id]-1;
        if(rows[sym].size()>=(sym?30:72))continue;
        L n=countPaths(id);
        pool<<id<<" "<<n<<" "<<sym+1<<"\n";
        rows[sym].push_back({n,id});
    }
    for(auto& v:rows)sort(v.begin(),v.end(),[](auto a,auto b){return tie(a.n,a.id)<tie(b.n,b.id);});
    for(int s=0;s<3;s++){
        U got=0;
        for(int sym:{1,0}){
            auto& v=rows[sym];U len=v.size()/3;
            for(U k=0;k<len&&got<(sym?1:4);k++){
                U i=s==2?3*len-1-k:s==0?k:len+len/2+(k%2?-(int(k)+1)/2:int(k)/2);
                if(add(v[i],vector<string>{"low","middle","high"}[s]))got++;
            }
        }
        check(got==4,"insufficient disjoint lists");
    }
    check(used.size()>=14*8*72,"slice overlap");
}
}
int main()try{
    threads=2;many::init("model","control",1);many::build();sampling::choose();
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
