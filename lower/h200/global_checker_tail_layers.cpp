// Right extension of left cosets of four independent edge 3-cycles.
#include <array>
#include <cassert>
#include <iostream>
#include <unordered_map>
#include <map>
#include <vector>
using namespace std;
using Edge=array<unsigned char,12>;
int main(int argc,char**){
    Edge move[16], cycle{}, low{};
    for(auto &m:move) for(auto &x:m){int i; if(!(cin>>i)||i<0||i>=12)return 1; x=i;}
    for(int f:{3,4,6,7}) for(int i=0;i<12;i++)if(move[f][i]!=i){
        int j=move[f][i],k=move[f][j];
        assert(!cycle[i] && k!=i && move[f][k]==i);
        cycle[i]=j+1;low[i]=min(i,min(j,k));
    }
    for(auto &x:cycle){assert(x);--x;}
    struct Node {int depth, paths;};
    unordered_map<unsigned long long,Node> seen;
    vector<Node*> starts,ends;
    int depth=0,paths=1;
    vector<Edge> front,next;
    auto insert=[&](Edge e){
        Edge rename{};
        unsigned long long key=0;
        for(auto &x:e){
            if(!rename[x]){
                int a=x,b=low[x];
                for(int t=0;t<3;t++){rename[a]=b+1;a=cycle[a];b=cycle[b];}
            }
            x=rename[x]-1;key=key*16+x;
        }
        auto [it,fresh]=seen.emplace(key,Node{depth,0});
        if(fresh){next.push_back(e);ends.push_back(&it->second);}
        if(it->second.depth==depth)it->second.paths+=paths;
    };
    insert({0,1,2,3,4,5,6,7,8,9,10,11});
    for(int d=0;d<=7;d++){
        front.swap(next);next.clear();cout<<front.size()<<' ';
        starts.swap(ends);ends.clear();
        if(argc>1){
            map<int,int> hist;
            for(auto p:starts)hist[p->paths]++;
            for(auto [n,f]:hist)cerr<<d<<" "<<n<<" "<<f<<"\n";
        }
        if(d==7)break;
        depth++;size_t row=0;
        for(auto &e:front){paths=starts[row++]->paths;for(auto &m:move){
            Edge child;
            for(int i=0;i<12;i++)child[i]=e[m[i]];
            insert(child);}
        }
    }
    cout<<'\n';
}
