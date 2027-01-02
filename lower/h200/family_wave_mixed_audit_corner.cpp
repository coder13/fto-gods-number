// Check two aligned entries and the transported-tip criterion.
#define MIXED_SAMPLE_LIBRARY
#include "family_wave_mixed_sample.cpp"
int main(int argc,char** argv)try{
    using namespace slice;
    require(argc==4);setup(argv[1],argv[2]);init();prepare();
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
        Site routeAction=id;
        for(U move:route)routeAction=applyMove(routeAction,a.moves[move]);
        require(routeAction==h);
        require(physical60==y&&projection.project(physical72)==y);
        require(physical72==get<1>(second));
        // Independently replay both inverse entries to their solved frames.
        // The universal ten-turn extension is the transported-tip theorem.
        require(n<=13&&m<=13&&cornerSafe(h));
        for(auto item:{tuple{t,v,first},tuple{u,w,second}}){
            auto [token,variant,entry]=item;
            auto [frame,solution]=solveEntry(token,variant);
            require(solution.size()<=13);
            auto x60=get<0>(entry);auto x72=get<1>(entry);
            for(U move:solution){x60=applyMove(x60,a.moves[move]);x72=applyMove(x72,b.moves[move]);}
            require(x60==a.goals[frame]&&x72==b.goals[frame]);
        }
        paths<<t<<" "<<v<<" "<<u<<" "<<w<<" ";
        constexpr char digits[]="0123456789abcdef";
        for(U move:route)paths<<digits[move];
        paths<<"\n";
        require(!equal(h.begin()+24,h.begin()+36,id.begin()+24));
        count++;
    }
    require(f.eof()&&count>0&&bool(paths));if(argc==6)require(stoul(argv[4])<count);
    cout<<"verified "<<count<<endl;
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
