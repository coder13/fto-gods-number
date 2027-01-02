// Count first arrivals and same-length alternatives at each normalized key.
#define GLOBAL_CHECKER_CELLS_LIBRARY
#include "global_checker_cells.cpp"

namespace arrivals {
using namespace mass;
constexpr U G=11520, trits=81, N=G*trits;
constexpr int D=cells::levels;
using Hist=array<array<L,12>,D>;
struct Seed {
    E v;             // normalized B permutation including the chosen stabilizer
    U group,anchor;  // edge class and A orbit, B anchor before multiplying by z
    B d;
    P middle;        // the aligned middle for the direct control
};
vector<Seed> seeds;
U cornerIndex[12*12*12*12*12];
vector<E> unB;
U diff[81][81];
B cost[N];
U directCount=0;
L directKeys=0;
U packed(const E& a){
    U z=0;
    for(int k=0;k<5;k++)z=z*12+a[k];
    return z;
}
// V acts on six pairs of sites with two parity constraints, so the
// images of one site in each of five different pairs identify a core.
inline U rankOf(const E& a){
    U j=cornerIndex[packed(a)];
    ck(j<G&&onB[j]==a,"not a V action");return j;
}
inline U distance(U x,U y){
    const E& p=unB[x/trits];
    const E& q=onB[y/trits];
    U z=0;
    for(int i=0;i<5;i++)z=z*12+p[q[i]];
    U j=cornerIndex[z];
    ck(j<G,"relative core");
    return cost[trits*j+diff[x%trits][y%trits]];
}
void init(){
    // locate otherwise chooses the first colour row seen in the DFS.
    // This preserves the key count but changes the ordering of ties.
    E row{};
    for(int i=0;i<12;i++)row[i]=i/3;
    do{locate(row);}while(next_permutation(row.begin(),row.end()));
    ck(orbitOf.size()==369600&&orbits.size()<256,"colour orbits");
    fill_n(cornerIndex,sizeof(cornerIndex)/sizeof(U),G);
    for(U j=0;j<G;j++){
        auto& i=cornerIndex[packed(onB[j])];
        ck(i==G,"five-site collision");i=j;
        unB.push_back(inverse(onB[j]));
    }
    // In this module BOTH coordinates use the H[0] corner numbering.
    // Transport the H[1] BFS table using full corner permutations.
    U fromB[G];
    for(U j=0;j<G;j++)fromB[j]=H[0].index.at(corner(H[1].core[j]));
    for(U i=0;i<trits;i++)for(U j=0;j<trits;j++){
        P t=prod(inv(H[1].trits[i]),H[1].trits[j]);
        auto k=find(H[1].trits.begin(),H[1].trits.end(),t)-H[1].trits.begin();
        ck(k<trits,"difference");diff[i][j]=k;
    }
    vector<U> q{0};
    fill_n(cost,N,B(255));cost[0]=0;
    for(U i=0;i<q.size();i++){
        U x=q[i],c=x/trits,a=x%trits;
        for(int j=0;j<8;j++){
            U f=array<U,4>{1,3,9,27}[j%4],dig=a/f%3;
            U t=a+f*((dig+1+j/4)%3)-f*dig;
            U y=H[1].arcs[c][j]*trits+t;
            auto& d=cost[fromB[y/trits]*trits+t];
            if(d==255){
                d=cost[fromB[c]*trits+a]+1;
                ck(d<=11,"B distance");q.push_back(y);
            }
        }
    }
    ck(q.size()==N,"B closure");
    for(U j=0;j<G;j++){
        array<int,12> row{};
        for(U a=0;a<trits;a++)++row[distance(0,trits*fromB[j]+a)];
        ck(row==H[1].hist[j],"B histogram");
    }
}
void add(P p,int depth){
    U addr=address(edge(p));
    if(!addr)return;
    U e=addr/1024-1;
    if(!multiplier(e))return;
    U slot=addr%1024;
    P m=prod(p,rightInv[slot]);
    ck(leftmin(edge(m))==representatives.at(e),"edge mismatch");
    auto k=middle(m);
    auto [o,h]=locate(k.a);
    E v=product(h,k.b),best=v;
    for(auto s:orbits[o].stab)best=min(best,product(s,v));
    E shift=product(best,inverse(k.b));
    U turn=H[0].index.at(corner(m));
    U anchor=trits*rankOf(product(shift,onB[turn]))+slot%trits;
    ck(o<256,"orbit overflow");
    seeds.push_back({best,U(e*256+o),anchor,B(depth),m});
}
void slow(P p,int last,int d){
    if(!d||find(F[0].begin(),F[0].end(),last%8)!=F[0].end())add(p,d);
    if(d==maxd)return;
    for(int i=0;i<16;i++){
        if(!d&&find(F[1].begin(),F[1].end(),i%8)==F[1].end())continue;
        if(last%8==i%8)continue;
        if(last%8>i%8&&prod(mv[last],mv[i])==prod(mv[i],mv[last]))continue;
        slow(prod(p,mv[i]),i,d+1);
    }
}
struct Mark {U tag,anchor;B d,dist;};
vector<Mark> seen(369600);
U epoch;
Hist bins{};
L base[D]{},supply[D]{};
U groups=0;
struct Record {B d;U anchor;B dist;};
// Enumerate all original corner actions, with no V relabelling, J
// quotient, or five-site rank. Only equal keys can share a B block.
void direct(const vector<const Seed*>& v,const Hist& want){
    Table<Record> map;
    map.reserve(v.size()*G);
    for(auto m:v){
        auto key=middle(m->middle);
        for(U c=0;c<G;c++){
            auto row=key.packed(inverse(onA[c]),colors(prod(sol,H[0].core[c]),Bset));
            U q=H[0].index.at(corner(prod(H[0].core[c],m->middle)));
            U a=q*trits+m->anchor%trits;
            auto [it,added]=map.emplace(row,Record{m->d,a,0});
            auto& r=it->second;
            if(!added&&r.d==m->d){
                auto core=[](U x){return lift(H[0].core[x/trits]);};
                P x=prod(core(r.anchor),H[1].trits[r.anchor%trits]);
                P y=prod(core(a),H[1].trits[a%trits]);
                P z=prod(inv(x),y);
                U j=H[0].index.at(corner(z));
                P b=prod(inv(lift(z)),z);
                U t=find(H[1].trits.begin(),H[1].trits.end(),b)-H[1].trits.begin();
                ck(t<trits,"aligned difference");
                r.dist=max(r.dist,cost[j*trits+t]);
            }
        }
    }
    Hist current{};
    for(auto& item:map)++current[item.second.d][item.second.dist];
    ck(current==want,"raw keys");
    directKeys+=map.size();++directCount;
}
void scan(const vector<const Seed*>& v,U g,U mult,bool control){
    vector<cells::Perm> actions;
    vector<U> anchors;
    vector<B> depths;
    auto& stabilizer=orbits[g].stab;
    for(auto m:v){
        for(const E& s:stabilizer){
            actions.emplace_back(product(s,m->v));
            anchors.push_back(trits*rankOf(product(s,onB[m->anchor/trits]))+m->anchor%trits);
            depths.push_back(m->d);
        }
        supply[m->d]+=mult;
    }
    Hist result{};
    for(auto& z:cells::factors[g]){
        auto src=cells::Perm::input(z.row);
        ck(++epoch>0,"epoch");
        for(size_t i=0;i<actions.size();i++){
            Mark& hit=seen[actions[i].apply(src)];
            B d=depths[i];
            if(hit.tag!=epoch){
                hit={epoch,anchors[i],d,0};
                result[d][0]+=z.copies;
            }else if(hit.d==d){
                B delta=distance(hit.anchor,anchors[i]);
                if(delta>hit.dist){
                    result[d][hit.dist]-=z.copies;
                    result[d][delta]+=z.copies;
                    hit.dist=delta;
                }
            }
        }
    }
    if(control)direct(v,result);
    for(int d=0;d<=maxd;d++)for(int k=0;k<12;k++)bins[d][k]+=result[d][k]*mult;
    ++groups;
}
void summarize(bool allChecks,bool firstOnly){
    sort(seeds.begin(),seeds.end(),[](const auto& a,const auto& b){
        if(a.group/256!=b.group/256)
            return representatives[a.group/256]<representatives[b.group/256];
        if(a.group!=b.group)return a.group<b.group;
        if(a.v!=b.v)return a.v<b.v;
        return tie(a.d,a.anchor)<tie(b.d,b.anchor);
    });
    vector<const Seed*> keep;
    U tests[19]{};
    for(size_t start=0,end;start<seeds.size();start=end){
        end=start;keep.clear();
        U mult=multiplier(seeds[start].group/256),g=seeds[start].group%256;
        for(;end<seeds.size()&&seeds[end].group==seeds[start].group;end++){
            const auto& m=seeds[end];
            if(end==start||m.v!=seeds[end-1].v)base[m.d]+=mult;
            else if(firstOnly||keep.back()->d!=m.d||keep.back()->anchor==m.anchor)continue;
            keep.push_back(&m);
        }
        // Preserve lexicographic order of p and then anchor within
        // a depth, including all distinct placements tied for earliest.
        stable_sort(keep.begin(),keep.end(),[](const auto* a,const auto* b){return a->d<b->d;});
        U h=orbits[g].stab.size();
        bool test=allChecks||(keep.size()>=3&&keep.size()<=90&&tests[h]<3);
        if(test)tests[h]++;
        scan(keep,g,mult,test);
    }
    for(int d=0;d<=maxd;d++){
        cout<<"arrival "<<d<<" "<<base[d]<<" "<<supply[d];
        for(auto n:bins[d])cout<<" "<<n;
        cout<<endl;
    }
    cout<<"groups "<<groups<<" controls "<<directCount<<" keys "<<directKeys<<endl;
}
void run(int d,bool audit,bool firstOnly){
    cells::elapsed();setup();
    mass::reduce=true;maxd=min(d,7);
    initialize();family.setup();init();
    maxd=d;
    if(d==8)seeds.reserve(24000000);
    if(audit)slow(id,-1,0);
    else{
        cells::prepareRotations();
        add(id,0);
        for(int f:F[1])for(int m:{f,f+8})cells::generate(mv[m],m,1,add);
    }
    cerr<<"accepted "<<seeds.size()<<" seconds "<<cells::elapsed()<<endl;
    cells::prep();
    summarize(d<=4,firstOnly);
    cerr<<"finished "<<cells::elapsed()<<endl;
}
}
int main(int argc,char** argv)try{
    ck(argc>=2&&argc<=4,"depth [--audit] [--first]");int d=stoi(argv[1]);
    ck(d>=2&&d<=8,"depth");bool audit=false,first=false;
    for(int i=2;i<argc;i++){
        string s=argv[i];
        if(s=="--audit")audit=true;
        else if(s=="--first")first=true;
        else ck(false,"unknown argument");
    }
    arrivals::run(d,audit,first);
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
