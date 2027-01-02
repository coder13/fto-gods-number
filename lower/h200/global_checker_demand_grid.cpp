// Every 14-turn solution to a 7+7 body must be downhill on each turn.
// Filter a whole Cartesian product rather than traverse it pair by pair.
#define DEMAND_JOIN_LIBRARY
#include "global_checker_demand_join.cpp"
namespace grid {
using namespace demand;
struct Row {E x; U source;};
using Rows=vector<Row>;
struct Config {U block,right;};
struct Step {U slot,rot;};
Step changeFrame[972][16];
U composeRight[972][12],mirror[16];
vector<array<U,648>> offsets;
bool direct=false,reduced=false;
P symmetry[576][2];
L smaller[16],fixed[16];
bool ordered[16][16];
// Keep the least move sequence under the symmetries of the edge,
// even when they exchange the two centre rows. The two input sets
// each have distance 7. Their product is invariant under this action.
L stabilizer(E e){
    fill_n(smaller,16,0);fill_n(fixed,16,0);
    int n=0;
    for(auto& g:symmetry)if(change(g[1],e,g[0])==e){
        ck(n<48,"edge stabilizer too large");
        auto p=g[0],q=inv(p);
        for(int i=0;i<16;i++){
            auto t=prod(q,prod(mv[i],p));
            int m=find(mv,mv+16,t)-mv;
            ck(m<16,"turn transport");
            if(m<i)smaller[i]|=L(1)<<n;
            if(m==i)fixed[i]|=L(1)<<n;
        }
        n++;
    }
    ck(n>0&&48%n==0,"edge stabilizer size");
    return (L(1)<<n)-1;
}
struct Axis {
    E initial;
    vector<E> original;
    array<Rows,8> layer;
    E current(P t)const{
        return change(id,initial,t);
    }
    Config init(E e){
        initial=e;
        layer[7].clear();
        original.clear();
        auto a=tag(e);
        auto& g=blocks[a.index];
        auto r=relation(rot[a.left],rightSide[a.right]);
        for(U i=0;i<N;i++)if(g.depth[i]==7){
            E x=unpack(bits[i]);
            auto raw=r.apply(x);
            layer[7].push_back({direct?raw:x,U(original.size())});
            original.push_back(raw);
        }
        return {a.index,a.right};
    }
    void apply(int d,const Block& g,const Rel& r){
        auto& out=layer[d-1];
        out.clear();
        for(auto& x:layer[d]){
            E y=r.apply(x.x);
            if(g.depth[rank24(code(y))]==d-1)out.push_back({direct?x.x:y,x.source});
        }
    }
    void filter(P t,int d){
        auto a=tag(current(t));
        auto& g=blocks[a.index];
        auto r=relation(inv(rot[a.left]),prod(t,inv(rightSide[a.right])));
        apply(d,g,r);
    }
    Config advance(Config c,U m,int d){
        Step s=changeFrame[c.right][m];
        auto& a=blocks[c.block].next[s.slot];
        apply(d,blocks[a.to],a.transform);
        return {a.to,composeRight[offsets[c.block][s.slot]][s.rot]};
    }
} axis[2];
struct Stat {
    L nodes=0,pairs=0,arcs=0,tests=0,raw=0;
} stats[15];
P mirrored[16];
B paid[16];
char seq[15];
const char* digits="0123456789ab";
void printEdge(E e){
    for(B x:e)cout<<digits[x-24];
}
template<bool slow>
void search(const P& p,const P& q,Config left,Config right,int u,int v,int prev,L group){
    int at=14-u-v;
    auto& st=stats[at];
    L n=axis[0].layer[u].size(),m=axis[1].layer[v].size();
    st.nodes++;st.pairs+=n*m;
    if(!at)ck(n&&m,"empty edge");
    if(u+v==0){
        ck(n*m==1,"nonunique finish");
        cout<<"hit ";printEdge(axis[0].initial);cout<<" ";
        for(auto& a:axis)for(auto x:a.original[a.layer[0][0].source])cout<<int(x);
        cout<<" "<<seq<<'\n';
        return;
    }
    for(int j=0;j<16;j++){
        int s=paid[j],d=s?v:u;
        if(d==0||(prev>=0&&prev%8==j%8))continue;
        if(reduced&&((prev>=0&&!ordered[prev][j])||(smaller[j]&group)))continue;
        auto& a=axis[s];
        st.arcs++;st.tests+=a.layer[d].size();st.raw+=n*m;
        seq[at]="0123456789abcdef"[j];
        if constexpr(slow){
            P pp=prod(p,mv[j]),qq=prod(q,mirrored[j]);
            a.filter(s?qq:pp,d);
            if(!a.layer[d-1].empty())search<true>(pp,qq,left,right,u-!s,v-s,j,group&fixed[j]);
        }else{
            Config l=left,r=right;
            if(s){
                r=a.advance(right,mirror[j],v);
                l.right=changeFrame[left.right][j].slot;
            }else{
                l=a.advance(left,j,u);
                r.right=changeFrame[right.right][mirror[j]].slot;
            }
            if(!a.layer[d-1].empty())search<false>(p,q,l,r,u-!s,v-s,j,group&fixed[j]);
        }
    }
}
void prepare(){
    for(int i=0;i<16;i++){
        for(int j=0;j<16;j++)
            ordered[i][j]=i<j||prod(mv[i],mv[j])!=prod(mv[j],mv[i]);
        paid[i]=find(F[0].begin(),F[0].end(),i%8)==F[0].end();
        mirrored[i]=prod(inv(swapSites),prod(mv[i],swapSites));
        mirror[i]=find(mv,mv+16,mirrored[i])-mv;
        ck(mirror[i]<16,"bad turn");
    }
    map<E,U> byEdge;
    for(U i=0;i<972;i++)byEdge[edge(rightSide[i])]=i;
    ck(byEdge.size()==972,"trit orbit");
    for(U i=0;i<972;i++){
        auto t=rightSide[i];
        for(U j=0;j<12;j++){
            auto z=prod(t,rot[j]);
            U k=byEdge.at(edge(z));
            ck(restrictTo(z,Bset)==restrictTo(rightSide[k],Bset),"frame composition");
            composeRight[i][j]=k;
        }
        for(U j=0;j<16;j++){
            P z=prod(t,mv[j]);
            if(paid[j]){
                U k=byEdge.at(edge(z));
                ck(restrictTo(z,Bset)==restrictTo(rightSide[k],Bset),"free update");
                changeFrame[i][j]={k,0};
            }else{
                U r=i/81,b=i%81;
                auto m=prod(prod(rot[r],mv[j]),inv(rot[r]));
                auto k=find(mv,mv+16,m)-mv;
                U f=find(F[0].begin(),F[0].end(),k%8)-F[0].begin();
                ck(k<16&&f<4&&prod(prod(H[1].trits[b],m),rot[r])==z,"paid update");
                changeFrame[i][j]={8*b+2*f+U(k/8),r};
            }
        }
    }
    offsets.resize(blocks.size());
    for(U h=0;h<blocks.size();h++){
        U k=0;
        for(auto& t:H[1].trits)for(int f:F[0])for(int j:{f,f+8}){
            auto s=prod(t,mv[j]);
            auto a=tag(change(id,blocks[h].edge,s));
            auto r=relation(inv(rot[a.left]),prod(s,inv(rightSide[a.right])));
            auto& w=blocks[h].next[k];
            ck(a.index==w.to&&r.slots==w.transform.slots&&r.name==w.transform.name,"arc");
            offsets[h][k++]=a.right;
        }
    }
}
void runGrid(){
    string key;
    int edges=0;
    L weighted=0;
    if(reduced){
        cin.read((char*)symmetry,sizeof symmetry);
        ck(cin.good(),"symmetries");
    }
    while(cin>>key){
        ck(key.size()==12,"edge");
        E e;
        for(int i=0;i<12;i++){
            auto k=string(digits).find(key[i]);
            ck(k<12,"digit");
            e[i]=24+k;
        }
        auto x=axis[0].init(e);
        auto y=axis[1].init(swapEdge(e));
        L group=reduced?stabilizer(e):0;
        if(reduced)weighted+=axis[0].layer[7].size()*axis[1].layer[7].size()
            *(48/__builtin_popcountll(group));
        if(direct)search<true>(id,id,x,y,7,7,-1,group);
        else search<false>(id,id,x,y,7,7,-1,group);
        edges++;
        if(edges==1||edges%250==0)
            cerr<<"edges "<<edges<<" nodes "<<stats[4].nodes<<" time "<<elapsed()<<endl;
    }
    ck(cin.eof(),"bad end");
    if(reduced)ck(weighted*11520==17293455360ULL,"grid weight");
    for(int i=0;i<15;i++){
        auto& t=stats[i];
        cout<<"level "<<i<<" "<<t.nodes<<" "<<t.pairs<<" "<<t.arcs<<" "<<t.tests<<" "<<t.raw<<'\n';
    }
}
}
#ifndef DEMAND_GRID_LIBRARY
int main(int argc,char**argv)try{
    using namespace grid;
    direct=argc==3&&string(argv[2])=="direct";
    reduced=argc==3&&string(argv[2])=="reduced";
    ck(argc==2||direct||reduced,"table path [direct|reduced]");
    elapsed();setup();initRows();geometry();readTable(argv[1]);
    prepare();runGrid();return 0;
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
#endif
