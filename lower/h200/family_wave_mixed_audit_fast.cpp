// Experimental packed-permutation replay, checked against the independent audit.
#define MIXED_SAMPLE_LIBRARY
#include "family_wave_mixed_sample.cpp"
int main(int argc,char** argv)try{
    using namespace slice;
    require(argc>=4);setup(argv[1],argv[2]);init();prepare();
    Site units[T];units[0]=id;
    for(U i=0;i<T;i++)for(U j=0;j<4;j++)if(i<unit[j]){
        Site p=applyMove(a.moves[faces[j]],back[arc[0][j]]);
        U t=i+unit[j];units[t]=applyMove(units[i],p);
        units[t+unit[j]]=applyMove(units[t],p);
    }
    map<Site,U> index;vector<Site> group(H);
    for(U c=0;c<C;c++)for(U t=0;t<T;t++){
        U k=c*T+t;group[k]=applyMove(core[c],units[t]);require(index.emplace(group[k],k).second);
    }
    set<U> bad[2];
    vector<U> far10;
    for(U x=0;x<H;x++)if(cost[x]>10){
        far10.push_back(x);
        auto xi=inv(group[x]);
        for(U y=0;y<H;y++){
            if(cost[y]>10)bad[0].insert(index.at(applyMove(group[y],xi)));
            if(cost[y]>9)bad[1].insert(index.at(applyMove(group[y],xi)));
        }
    }
    // Build the physical permutation of each B action from its actual
    // parent move. This retains all sticker identities during composition.
    Row<72> physicalId; iota(physicalId.begin(),physicalId.end(),0);
    vector<Row<72>> actions(H),inverseActions(H);
    vector<B> ready(H);
    actions[0]=physicalId;ready[0]=1;
    auto invert=[](const Row<72>& x){
        Row<72> y;for(U i=0;i<72;i++)y[x[i]]=i;return y;
    };
    function<void(U)> buildAction=[&](U k){
        if(ready[k])return;
        U p=parent[k],m=via[k];require(m<8&&p!=k);
        buildAction(p);
        actions[k]=applyMove(actions[p],b.moves[faces[m%4]+8*(m/4)]);
        ready[k]=1;
    };
    for(U k=0;k<H;k++){
        buildAction(k);inverseActions[k]=invert(actions[k]);
        require(projection.project(applyMove(b.goals[0],actions[k]))==
                applyMove(a.goals[0],group[k]));
    }
    auto replay=[](L token,U variant){
        U n=token>>60,frame=(token&((1ULL<<60)-1))>>(4*n);
        require(n>=2&&n<=13&&frame<12&&variant<128);
        Site x=a.goals[frame];auto y=b.goals[frame];
        for(int j=int(n)-1;j>=2;j--){
            U m=(token>>(4*j))&15;
            x=applyMove(x,a.moves[m]);y=applyMove(y,b.moves[m]);
        }
        constexpr U af[4]={0,1,2,5};
        U m=variant<64?af[(variant/8)%4]+8*((variant/32)%2)
                        :faces[(variant/8)%4]+8*((variant/32)%2);
        U k=af[variant%4]+8*((variant/4)%2);
        for(U move:{m,k}){x=applyMove(x,a.moves[move]);y=applyMove(y,b.moves[move]);}
        require(x==projection.project(y));return tuple{x,y,n};
    };
    auto solveEntry=[](L token,U variant){
        U n=token>>60,frame=(token&((1ULL<<60)-1))>>(4*n);
        constexpr U af[4]={0,1,2,5};
        U first=variant<64?af[(variant/8)%4]+8*((variant/32)%2)
                        :faces[(variant/8)%4]+8*((variant/32)%2);
        U second=af[variant%4]+8*((variant/4)%2);
        vector<U> path{second^8,first^8};
        for(U j=2;j<n;j++)path.push_back(((token>>(4*j))&15)^8);
        return pair{frame,path};
    };
    ifstream f(argv[3]);require(bool(f));L t,u;U v,w;string hex;U count=0;
    ofstream paths(string(argv[3])+".paths");require(bool(paths));
    set<Site> blocks;
    while(f>>t>>v>>u>>w>>hex){
        require(hex.size()==120);Site h;
        for(U j=0;j<60;j++){int x=stoi(hex.substr(2*j,2),nullptr,16);require(x<60);h[j]=x;}
        auto first=replay(t,v),second=replay(u,w);
        Site x=get<0>(first),y=get<0>(second);U n=get<2>(first),m=get<2>(second);
        U best=0;
        auto corners=[&](U c){
            Row<24> z;for(U j=0;j<24;j++)z[j]=x[core[c][j]];return z;
        };
        auto ck=corners(0);
        for(U c=1;c<C;c++){auto z=corners(c);if(z<ck){ck=z;best=c;}}
        Site raw=applyMove(x,core[best]),key=raw;
        for(U j=1;j<T;j++)key=min(key,applyMove(raw,units[j]));
        require(blocks.insert(key).second);
        require(applyMove(x,h)==y);
        U d=index.at(inv(h));
        U action=index.at(h);
        vector<U> route;
        for(U j=action;j;){
            U move=via[j];require(move<8);
            route.push_back(faces[move%4]+8*(move/4));
            j=parent[j];
        }
        reverse(route.begin(),route.end());
        auto physical60=x;auto physical72=get<1>(first);
        for(U move:route){
            physical60=applyMove(physical60,a.moves[move]);
            physical72=applyMove(physical72,b.moves[move]);
        }
        require(physical60==y&&projection.project(physical72)==y);
        // Exercise both branches of the constructive two-entry cover.
        // Every target action is checked by direct replay when requested.
        bool query=argc==6;
        U wanted=query?stoul(argv[4]):0;
        require(argc==4||query);
        U probes=query?(count==wanted?1:0):33;
        if(!query){
            auto [frame0,sol0]=solveEntry(t,v);
            auto [frame1,sol1]=solveEntry(u,w);
            Row<72> solPerm[2]={physicalId,physicalId};
            for(U m:sol0)solPerm[0]=applyMove(solPerm[0],b.moves[m]);
            for(U m:sol1)solPerm[1]=applyMove(solPerm[1],b.moves[m]);
            for(U probe=0;probe<33;probe++){
                U k=probe<32?far10[probe]:((count*104729ULL+17)%H);
                auto target=applyMove(x,group[k]);
                bool useFirst=cost[k]+n<=23;
                U suffix=useFirst?k:index.at(applyMove(inv(h),group[k]));
                require(cost[suffix]+(useFirst?n:m)<=23);
                auto reached=applyMove(useFirst?get<1>(first):get<1>(second),actions[suffix]);
                require(projection.project(reached)==target);
                auto target72=applyMove(get<1>(first),actions[k]);
                target72=applyMove(target72,inverseActions[suffix]);
                target72=applyMove(target72,solPerm[useFirst?0:1]);
                require(target72==b.goals[useFirst?frame0:frame1]);
            }
        }
        if(query)
        for(U probe=0;probe<probes;probe++){
            U k=probe<32?0:((count*104729ULL+17)%H);
            if(query){
                auto p=id;
                for(char ch:string(argv[5])){
                    U move=string("0123456789abcdef").find(ch);
                    require(move<16&&find(faces.begin(),faces.end(),move%8)!=faces.end());
                    p=applyMove(p,a.moves[move]);
                }
                k=index.at(p);
            }else if(probe<32)k=far10[probe];
            auto target=applyMove(x,group[k]);
            U suffix=k;bool useFirst=cost[k]+n<=23;
            if(!useFirst)suffix=index.at(applyMove(inv(h),group[k]));
            require(cost[suffix]+(useFirst?n:m)<=23);
            auto target72=get<1>(first);
            auto reached=useFirst?get<1>(first):get<1>(second);
            auto [frame,solve]=useFirst?solveEntry(t,v):solveEntry(u,w);
            vector<U> movesBack;
            for(U j=suffix;j;){
                U move=via[j];movesBack.push_back(faces[move%4]+8*(move/4));
                j=parent[j];
            }
            reverse(movesBack.begin(),movesBack.end());
            for(U move:movesBack)reached=applyMove(reached,b.moves[move]);
            require(projection.project(reached)==target);
            // Start at the same physical target and execute the complete
            // solving scramble, including the inverse of the chosen entry.
            vector<U> solution;
            for(auto it=movesBack.rbegin();it!=movesBack.rend();++it)solution.push_back(*it^8);
            solution.insert(solution.end(),solve.begin(),solve.end());
            require(solution.size()<=23);
            vector<U> targetPath;
            for(U j=k;j;){
                U move=via[j];targetPath.push_back(faces[move%4]+8*(move/4));j=parent[j];
            }
            reverse(targetPath.begin(),targetPath.end());
            for(U move:targetPath)target72=applyMove(target72,b.moves[move]);
            for(U move:solution)target72=applyMove(target72,b.moves[move]);
            require(target72==b.goals[frame]);
            if(query){
                constexpr char digits[]="0123456789abcdef";
                cout<<"row "<<count<<" frame "<<frame<<" length "<<solution.size()<<" solution ";
                for(U move:solution)cout<<digits[move];
                cout<<endl;
            }
        }
        paths<<t<<" "<<v<<" "<<u<<" "<<w<<" ";
        constexpr char digits[]="0123456789abcdef";
        for(U move:route)paths<<digits[move];
        paths<<"\n";
        require(!equal(h.begin()+24,h.begin()+36,id.begin()+24));
        // Receipts may use a conservative 10/9 budget for shorter entries.
        if(n<=13&&m<=13)require(!bad[0].count(d));
        else if(n<=13&&m<=14)require(!bad[1].count(d));
        else if(m<=13&&n<=14)require(!bad[1].count(index.at(h)));
        else require(false);
        count++;
    }
    require(f.eof()&&count>0&&bool(paths));if(argc==6)require(stoul(argv[4])<count);
    cout<<"verified "<<count<<endl;
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
