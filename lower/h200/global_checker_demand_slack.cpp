// A prefix advances one list of rows. The minimum of the other list
// supplies the most generous possible remaining budget for each row.
#define DEMAND_GRID_LIBRARY
#include "global_checker_demand_grid.cpp"

namespace slack {
using namespace grid;
struct Entry { E x; U source; B cost; };
struct Level {
    vector<Entry> rows;
    int least=99;
    Config cfg{};
    void clear(){rows.clear();least=99;}
    void add(E x,U source,B cost){
        rows.push_back({x,source,cost});
        least=min(least,int(cost));
    }
};
struct List {
    vector<E> original;
    Level pool[24];
    void startList(E edge0,const set<E>& rows){
        original.clear();
        auto a=tag(edge0);
        auto r=relation(inv(rot[a.left]),inv(rightSide[a.right]));
        auto& level=pool[0];
        level.clear();
        level.cfg={a.index,a.right};
        for(auto& x:rows){
            E z=r.apply(x);
            level.add(z,original.size(),blocks[a.index].depth[rank24(code(z))]);
            original.push_back(x);
        }
    }
    bool next(int depth,Config cfg,int m,int bound){
        if(bound<0)return false;
        auto& from=pool[depth];
        auto& to=pool[depth+1];
        to.clear();
        auto s=changeFrame[cfg.right][m];
        auto& a=blocks[cfg.block].next[s.slot];
        to.cfg={a.to,composeRight[grid::offsets[cfg.block][s.slot]][s.rot]};
        auto& dist=blocks[a.to].depth;
        for(auto& r:from.rows){
            if(r.cost>bound+1)continue;
            E y=a.transform.apply(r.x);
            B cost=dist[rank24(code(y))];
            if(cost<=bound)to.add(y,r.source,cost);
        }
        return !to.rows.empty();
    }
} lists[2];
E current;
char path[24]{};
L nodes[24]{},checks[24]{};
int budget;
void searchSlack(Config left,Config right,int u,int v,int prev){
    int at=u+v;
    ++nodes[at];
    auto& l=lists[0].pool[u];
    auto& r=lists[1].pool[v];
    if(!l.least&&!r.least){
        for(auto& a:l.rows)if(!a.cost)for(auto& b:r.rows)if(!b.cost){
            cout<<"hit ";printEdge(current);cout<<" ";
            for(auto c:lists[0].original[a.source])cout<<int(c);
            for(auto c:lists[1].original[b.source])cout<<int(c);
            cout<<" "<<string(path,at)<<'\n';
        }
    }
    if(at==budget)return;
    for(int j=0;j<16;j++){
        if(prev>=0&&(j%8==prev%8||!ordered[prev][j]))continue;
        path[at]="0123456789abcdef"[j];
        int rem=budget-at-1;
        Config x=left,y=right;
        int s=paid[j];
        if(s){
            if(rem<l.least)continue;
            checks[at]+=r.rows.size();
            if(!lists[1].next(v,y,mirror[j],rem-l.least))continue;
            y=lists[1].pool[v+1].cfg;
            x.right=changeFrame[x.right][j].slot;
        }else{
            if(rem<r.least)continue;
            checks[at]+=l.rows.size();
            if(!lists[0].next(u,x,j,rem-r.least))continue;
            x=lists[0].pool[u+1].cfg;
            y.right=changeFrame[y.right][mirror[j]].slot;
        }
        searchSlack(x,y,u+!s,v+s,j);
    }
}
void evaluate(){
    map<E,array<set<E>,2>> buckets;
    set<array<B,36>> bodies;
    P x;
    U count=0;
    while(cin.read((char*)&x,60)){
        array<B,36> body;
        copy_n(x.begin()+24,36,body.begin());bodies.insert(body);
        auto& b=buckets[edge(x)];
        b[0].insert(colors(x,Bset));
        b[1].insert(colors(prod(swapNames,prod(x,swapSites)),Bset));
        count++;
    }
    ck(cin.eof()&&cin.gcount()==0,"truncated");
    L products=0;
    for(auto& item:buckets){
        current=item.first;
        auto& b=item.second;
        products+=b[0].size()*b[1].size();
        lists[0].startList(current,b[0]);
        lists[1].startList(swapEdge(current),b[1]);
        searchSlack(lists[0].pool[0].cfg,lists[1].pool[0].cfg,0,0,-1);
    }
    cout<<"input "<<count<<" "<<bodies.size()<<" "<<buckets.size()<<" "<<products<<endl;
    for(int i=0;i<=budget;i++)cout<<"depth "<<i<<" "<<nodes[i]<<" "<<checks[i]<<endl;
    cerr<<"depth "<<budget<<" time "<<elapsed()<<endl;
}
}
int main(int argc,char**argv)try{
    using namespace slack;
    ck(argc==3,"table and budget");
    budget=stoi(argv[2]);
    ck(budget>=1&&budget<=23,"turn range");
    elapsed();setup();initRows();geometry();readTable(argv[1]);
    prepare();evaluate();return 0;
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
