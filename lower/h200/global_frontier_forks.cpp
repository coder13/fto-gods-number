// Count different actions of shortest setups ending at one centre
// partition. Two site permutations inside equal triples act identically.
#include "global_frontier.hpp"
using namespace frontier;
U home;
vector<B> distanceHome;
map<U,map<State,U>> rows;
void dfs(U target,U q,U d,State t,U text){
    if(!d){
        check(q==home,"last step");
        State x=solved;
        for(int j=0;j<60;j++)x[j]=solved[t[j]];
        rows[target].emplace(x,text);
        return;
    }
    for(U m=0;m<16;m++){
        U y=sh[m][0]->apply(q);
        if(distanceHome[y]+1!=d)continue;
        State r;
        for(int j=0;j<60;j++)r[j]=moves[m^8][t[j]];
        dfs(target,y,d-1,r,(text<<4)|m);
    }
}
int main(int argc,char** argv)try{
    init();home=query(solved).second;distanceHome.assign(range,255);distanceHome[home]=0;
    int last=argc>1?stoi(argv[1]):5;check(last<=6,"depth");
    State id; iota(id.begin(),id.end(),0);
    vector<U> current{home},next;
    for(int d=1;d<=last;d++){
        next.clear();
        for(auto x:current)for(int m=0;m<16;m++){
            U y=sh[m][0]->apply(x);
            if(distanceHome[y]==255){next.push_back(y);distanceHome[y]=d;}
        }
        current.swap(next);
        map<int,pair<L,L>> census;
        for(U x:current){
            bool best=true;U stab=0;
            for(U g=0;g<G;g++){
                U y=sh[16][g]->apply(x);
                if(y<x){best=false;break;}
                if(y==x)stab++;
            }
            if(!best)continue;
            check(stab&&G%stab==0,"orbit");
            dfs(x,x,d,id,0);
            auto& z=rows.at(x);auto& c=census[z.size()];
            c.first++;c.second+=G/stab;
            if(z.size()>1){
                cout<<d<<" "<<x<<" "<<G/stab<<" "<<z.size();
                for(auto& [a,w]:z)cout<<" "<<hex<<w<<dec;
                cout<<"\n";
            }
        }
        for(auto [k,c]:census)cerr<<d<<" "<<k<<" "<<c.first<<" "<<c.second<<endl;
        rows.clear();
    }
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
