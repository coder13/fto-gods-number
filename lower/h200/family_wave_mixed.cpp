// Check mixed-edge offsets using the existing physical checkerboard tables.
#define FAMILY_FAN_LIBRARY
#define main unused_dual_main
#include "family_wave_dual.cpp"
#undef main
int main(int argc,char** argv)try{
    using namespace slice;
    require(argc==3);setup(argv[1],argv[2]);cerr<<"setup ok"<<endl;
    init();prepare();dual::initSide();cerr<<"group ok"<<endl;
    Site unitSite[T];unitSite[0]=id;
    for(U i=0;i<T;i++)for(U j=0;j<4;j++)if(i<unit[j]){
        Site p=applyMove(a.moves[faces[j]],back[arc[0][j]]);
        U t=i+unit[j];unitSite[t]=applyMove(unitSite[i],p);
        unitSite[t+unit[j]]=applyMove(unitSite[t],p);
    }
    map<Site,U> lookup;
    vector<Site> physical(H);
    for(U c=0;c<C;c++)for(U t=0;t<T;t++){
        U i=c*T+t;
        physical[i]=applyMove(core[c],unitSite[t]);
        require(lookup.emplace(physical[i],i).second);
    }
    for(auto [r,s,expected]:vector<tuple<U,U,U>>{{10,10,145},{9,10,53604},{10,9,53604}}){
        vector<U> left,right;
        for(U i=0;i<H;i++){
            if(cost[i]>r)left.push_back(i);
            if(cost[i]>s)right.push_back(i);
        }
        vector<U> offsets(H);
        for(U x:left){
            auto xi=inv(physical[x]);
            for(U y:right){
                auto z=applyMove(physical[y],xi);
                auto p=lookup.find(z);require(p!=lookup.end());offsets[p->second]++;
            }
        }
        U count=0,zeroEdge=0;L mass=0;
        for(U k=0;k<H;k++)if(offsets[k]){
            count++;zeroEdge+=k%T==0;mass+=offsets[k];
        }
        require(count==expected&&mass==L(left.size())*right.size());
        cout<<"r "<<r<<" s "<<s<<" offsets "<<count<<" zero_edge "<<zeroEdge
            <<" mass "<<mass<<" safe "<<H-count<<endl;
    }
    return 0;
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
