// Expand the known full-state layers at canonical edges only. Every
// shorter prefix remains shorter after any fixed extension.
vector<Ax> strict7(N),single7(N);
#include "global_checker_prefix_eight.hpp"
bool seven=false;
void expandSeven(){
    State sites[48],colors[48];
    for(int g=0;g<48;g++){
        for(auto p:{&sites[g],&colors[g]})for(auto &x:*p){int a;cin>>a;assert(cin&&a>=0&&a<60);x=a;}
        for(int j=0;j<12;j++)assert(sites[g][24+act[g].site[j]]==24+j);
    }
    if(stride8){
        for(auto &x:source8)x.resize(N);
        for(int g=0;g<48;g++)for(int i=0;i<60;i++){
            undoSite[g][sites[g][i]]=i;undoColour[g][colors[g][i]]=i;
        }
    }
    vector<vector<int>> stab(N);
    for(int i=0;i<N;i++)if(mass[i]<48){
        for(int g=0;g<48;g++){
            Row t=mul(rep[i],act[g].site);
            if(mul(act[g].labels[t[0]],t)==rep[i])stab[i].push_back(g);
        }
        assert(stab[i].size()*mass[i]==48);
    }
    auto transform=[&](const State& x,int g){
        State y;
        auto &c=colour[colors[g][x[sites[g][24]]]-24];
        for(int i=0;i<60;i++)y[i]=c[colors[g][x[sites[g][i]]]];
        return y;
    };
    for(int k=6;k<=7;k++){
        struct Hit {State y;int last;};
        vector<Hit> hits;
        for(limit=k-2;limit<k;limit++){
            seen.clear();visit(home,-1,0);
            for(auto &[x,mask]:seen){
                if(mask&16)continue;
                Row e;for(int i=0;i<12;i++)e[i]=x[i+24]-24;
                for(int a=0;a<4;a++)if((mask>>5)&~(1<<a))
                for(int m=4*(k-limit-1);m<4*(k-limit);m++){
                    int j=locate(mul(e,layer[a][m]));
                    State t;for(int i=0;i<60;i++)t[i]=x[block[a][m][i]];
                    auto y=transform(t,j%48);int b=act[j%48].axis[a];
                    for(int i=0;i<12;i++)assert(y[24+i]==24+rep[j/48][i]);
                    if(mass[j/48]==48)hits.push_back({y,b});
                    else for(int g:stab[j/48])hits.push_back({transform(y,g),act[g].axis[b]});
                }
            }
        }
        // seen now contains every state through k-1. Resetting the
        // auxiliary raw counters is necessary before the original DP.
        sort(hits.begin(),hits.end(),[](auto &a,auto &b){return a.y<b.y;});
        vector<Ax> out(N);auto old=seen.begin();
        for(size_t i=0,j;i<hits.size();i=j){
            auto &y=hits[i].y;int mask=0;
            for(j=i;j<hits.size()&&hits[j].y==y;j++)mask|=1<<hits[j].last;
            while(old!=seen.end()&&old->first<y)++old;
            if(old!=seen.end()&&old->first==y)continue;
            Row e;for(int u=0;u<12;u++)e[u]=y[u+24]-24;
            int h=locate(e)/48;assert(rep[h]==e);
            for(int a=0;a<4;a++)if(!(mask>>a&1))out[h][a]++;
            if(stride8)source8[k-6][h].push_back({y,mask});
            if(k==7&&!(mask&(mask-1)))single7[h][__builtin_ctz(mask)]++;
        }
        if(k==6)assert(out==strict6);
        else strict7.swap(out);
        cout<<"expanded "<<k<<" "<<hits.size()<<endl;
    }
    seen.clear();
}
