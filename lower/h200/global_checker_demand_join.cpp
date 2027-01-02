// Join the two one-class distances by the common edge permutation.
// A sum of independent minima is a lower bound, not an attainable total.
#define DEMAND_LIBRARY
#include "global_checker_demand.cpp"

namespace demand {
P swapSites,swapNames;
vector<B> local(N);
EdgeID tag(E e){return ids.at(pack(canonical(e)));}
E swapEdge(E e){return change(swapNames,e,swapSites);}

void readTable(const char* path){
    ifstream in(path,ios::binary);
    in.read((char*)local.data(),N);
    ck(local==palette(),"bad palette index");
    for(auto& g:blocks){
        in.read((char*)g.depth.data(),N);
        ck(*max_element(g.depth.begin(),g.depth.end())<=8,"bad layer");
    }
    ck(in.good()&&in.peek()==EOF,"bad table");
    cin.read((char*)&swapSites,60);
    cin.read((char*)&swapNames,60);
    ck(cin.good()&&prod(swapNames,prod(sol,swapSites))==sol,"swap action");
    for(int f:F[0]){
        auto z=prod(inv(swapSites),prod(mv[f],swapSites));
        bool ok=false;
        for(int i:F[1])if(z==mv[i]||z==mv[i+8])ok=true;
        ck(ok,"swap faces");
    }
}
pair<int,int> score(P x){
    EdgeID t=tag(edge(x));
    E y=relation(inv(rot[t.left]),inv(rightSide[t.right])).apply(colors(x,Bset));
    B joint=blocks[t.index].depth[rank24(code(y))];
    static map<C,P> cornerToAction;
    if(cornerToAction.empty())for(auto& k:H[1].core)
        cornerToAction[corner(prod(sol,k))]=inv(k);
    B normalized=local[rank24(code(colors(prod(x,cornerToAction.at(corner(x))),A)))];
    return {joint,normalized};
}
void extreme(E e,int label){
    auto t=tag(e);
    auto& g=blocks[t.index];
    for(U i=0;i<N;i++)if(g.depth[i]>=7){
        E raw=relation(rot[t.left],rightSide[t.right]).apply(unpack(bits[i]));
        cout<<"row "<<label<<" "<<int(g.depth[i])<<" ";
        for(int v:raw)cout<<v;
        cout<<'\n';
    }
}
void join(){
    using cells::Wide;
    vector<array<U,9>> hist(blocks.size());
    for(U i=0;i<blocks.size();i++)for(int d:blocks[i].depth)hist[i][d]++;
    Wide sums[9][9]{};
    U pop=0,classes=0;
    string key;int stab;
    map<pair<U,U>,L> incidence;
    while(cin>>key>>stab){
        ck(key.size()==12&&stab>0&&576%stab==0,"bad representative");
        E e{};
        for(int k=0;k<12;k++){
            auto j=string("0123456789ab").find(key[k]);
            ck(j<12,"bad edge");
            e[k]=24+j;
        }
        U i=tag(e).index,j=tag(swapEdge(e)).index;
        incidence[{i,j}]+=576/stab;
        if(hist[i][8]||hist[j][8]||(hist[i][7]&&hist[j][7])){
            cout<<"extreme "<<key<<" "<<stab<<" "<<i<<" "<<j<<'\n';
            extreme(e,0);
            extreme(swapEdge(e),1);
            for(U a:{i,j}){
                cout<<"hist";
                for(auto n:hist[a])cout<<" "<<n;
                cout<<'\n';
            }
        }
        pop+=576/stab;classes++;
    }
    ck(cin.eof()&&classes==416888&&pop==239500800,"edge reps");
    for(auto entry:incidence){
        auto [i,j]=entry.first;
        for(int u=0;u<9;u++)for(int v=0;v<9;v++){
            // Symmetrizing accounts for the actions exchanging A and B.
            Wide n=Wide(hist[i][u])*hist[j][v]*entry.second*480;
            sums[u][v]+=n;sums[v][u]+=n;
        }
    }
    for(int i=0;i<9;i++){
        cout<<"joint "<<i;
        for(int j=0;j<9;j++)cout<<" "<<cells::decimal(sums[i][j]);
        cout<<endl;
    }
}
void queries(){
    P x;
    while(cin.read((char*)&x,60)){
        auto [a,b]=score(x);
        auto [c,d]=score(prod(swapNames,prod(x,swapSites)));
        cout<<a<<" "<<b<<" "<<c<<" "<<d<<'\n';
    }
    ck(cin.eof()&&cin.gcount()==0,"short query");
}
}
#ifndef DEMAND_JOIN_LIBRARY
int main(int argc,char**argv)try{
    using namespace demand;
    ck(argc==3,"pass table and join or query");
    setup();initRows();geometry();
    readTable(argv[1]);
    if(string(argv[2])=="join")join();
    else if(string(argv[2])=="query")queries();
    else ck(false,"mode");
    return 0;
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
#endif
