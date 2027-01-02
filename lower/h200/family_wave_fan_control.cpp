// Reference. Replay both complete 15-turn paths, compare actual centre rows,
// and test individual suffixes rather than masks of simultaneous edge offsets.
#define FAMILY_FAN_LIBRARY
#include "family_wave_fan.cpp"
namespace control {
using namespace multi;
vector<U> outside[4];
bool covers(vector<U>& entries){
    if(entries.empty())return false;
    sort(entries.begin(),entries.end(),[](U x,U y){return (x&3)<(y&3);});
    U r=entries[0]&3;
    if(!r)return true;
    if(entries.size()==1)return false;
    vector<U> d;
    for(U j=1;j<entries.size();j++){
        U z=fast(invCore[entries[j]>>2],entries[0]>>2);
        require(z==compose(invCore[entries[j]>>2],entries[0]>>2));
        d.push_back(z);
    }
    for(U x:outside[r]){
        bool ok=false;
        for(U j=0;j<d.size();j++){
            if(cost[T*fast(d[j],x/T)+x%T]<=11-(entries[j+1]&3)){ok=true;break;}
        }
        if(!ok)return false;
    }
    return true;
}
void checkLane(const char* path,int jobs,U m){
    double t=now();
    vector<L> entries[2];
    Site edge[2];
    for(int j=0;j<2;j++){
        auto& v=entries[j];
        v=read(path,jobs,ext[m][j],edge[j],true,0,ext[m][1-j]);
        sort(v.begin(),v.end());
        v.erase(unique(v.begin(),v.end(),[](L x,L y){return (x>>2)==(y>>2);}),v.end());
    }
    require(equal(edge[0].begin()+24,edge[0].begin()+36,edge[1].begin()+24));
    double loaded=now();
    Stats s;U at[2]{};vector<U> piece[2],all;
    auto key=[&](int j){return at[j]<entries[j].size()?entries[j][at[j]]>>16:~L(0);};
    for(;;){
        L k=min(key(0),key(1));
        if(k==~L(0))break;
        all.clear();
        for(int j=0;j<2;j++){
            piece[j].clear();
            while(key(j)==k){
                U v=entries[j][at[j]++]&65535;piece[j].push_back(v);all.push_back(v);
            }
        }
        s.blocks++;s.starts+=all.size();s.multi+=all.size()>1;
        if(all.size()==1){
            if((all[0]&3)==0){s.shorter++;if(piece[0].empty())s.second++;else s.first++;}
            else s.single[all[0]&3]++;
            continue;
        }
        bool left=covers(piece[0]),right=covers(piece[1]);
        sort(all.begin(),all.end());
        all.erase(unique(all.begin(),all.end(),[](U x,U y){return (x>>2)==(y>>2);}),all.end());
        bool ok=covers(all);U best=all.front()&3;
        require(ok||(!left&&!right));
        s.first+=left;s.second+=right;s.both+=left&&right;
        if(!best){s.shorter++;continue;}
        s.tested++;s.cnt[best]++;
        if(ok){
            s.combined++;s.byTwo+=all.size()==2;s.done[best]++;
            s.shared+=!left&&!right;s.shared8+=!left&&!right&&best==3;
        }
    }
    s.print(m);cout<<"load "<<loaded-t<<" compare "<<now()-loaded<<" elapsed "<<now()<<endl;
}
}
int main(int argc,char** argv)try{
    using namespace slice;
    require(argc==6);int jobs=stoi(argv[4]),m=stoi(argv[5]);
    require(m>=0&&m<8&&jobs>0&&jobs<=4);
    setup(argv[1],argv[2]);init();prepare();
    for(U k=1;k<=3;k++)for(U i=0;i<H;i++)if(cost[i]>11-k)control::outside[k].push_back(i);
    control::checkLane(argv[3],jobs,m);
    return 0;
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
