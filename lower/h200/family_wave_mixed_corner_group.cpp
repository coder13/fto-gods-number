// Exhaustively compare the transported-tip predicate with the old offset table.
#define MIXED_SAMPLE_LIBRARY
#include "family_wave_mixed_sample.cpp"
int main(int argc,char** argv)try{
    using namespace slice;
    require(argc==3);setup(argv[1],argv[2]);verifyMoveProjection();init();prepare();
    Site units[T];units[0]=id;
    for(U i=0;i<T;i++)for(U j=0;j<4;j++)if(i<unit[j]){
        Site p=applyMove(a.moves[faces[j]],back[arc[0][j]]);
        U t=i+unit[j];units[t]=applyMove(units[i],p);
        units[t+unit[j]]=applyMove(units[t],p);
    }
    vector<Site> group(H);map<Site,U> index;
    for(U c=0;c<C;c++)for(U t=0;t<T;t++){
        U k=c*T+t;group[k]=applyMove(core[c],units[t]);require(index.emplace(group[k],k).second);
    }
    set<U> forbidden;
    for(U x=0;x<H;x++)if(cost[x]>10){
        auto xi=inv(group[x]);
        for(U y=0;y<H;y++)if(cost[y]>10)forbidden.insert(index.at(applyMove(group[y],xi)));
    }
    U accepted=0,old=0,extra=0,invalid=0;
    for(auto& h:group){
        bool c=cornerSafe(h);require(c==cornerSafeFast(h));bool b=!forbidden.count(index.at(inv(h)));
        accepted+=c;old+=b;extra+=c&&!b;invalid+=b&&!c;
    }
    cout<<"actions "<<H<<" corner "<<accepted<<" old "<<old
        <<" corner_only "<<extra<<" old_only "<<invalid<<endl;
    require(!extra);
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
