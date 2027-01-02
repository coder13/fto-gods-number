// Reachability through AA with free edge alignment. No move budget on
// the outer groups. Do not infer positive coverage at a target cost.
#define GLOBAL_CHECKER_CELLS_LIBRARY
#include "global_checker_cells.cpp"
#define GLOBAL_CHECKER_SAME_LIBRARY
#include "global_checker_same.cpp"

namespace same {
Support table;
struct Entry { L tag; Key t; B depth; };
vector<Entry> all;
int depth;
bool audit;
U checked[9]{};
void control(P m,E x,U t){
    vector<U> hits(columns);
    set<E> names;
    for(auto a:H[0].core){
        auto p=prod(a,m);
        P y=prod(prod(sol,p),inv(H[0].core[H[0].index.at(corner(p))]));
        ck(corner(y)==corner(sol)&&colors(y,A)==x,"physical key");
        auto z=colors(y,Bset);
        U j=table.where[code(z)];
        ck(j<columns&&table.reaches(t,j),"physical eligibility");
        if(names.insert(z).second)hits[j]++;
    }
    for(U j=0;j<columns;j++)
        ck(hits[j]==(table.reaches(t,j)?table.weight[j]:0),"incomplete palette");
}
void add(P p,int d){
    U a=mass::address(edge(p));
    if(!a)return;
    U e=a/1024-1;
    if(!mass::multiplier(e))return;
    P m=prod(p,mass::rightInv.at(a%1024));
    ck(leftmin(edge(m))==mass::representatives.at(e),"alignment");
    P factor=H[0].core[H[0].index.at(corner(m))];
    E q=restrictTo(prod(m,inv(factor)),Bset);
    E x=colors(prod(sol,m),A);
    Key t=table.which[rankEven(q)];
    ck(t<templates,"bad template");
    if(checked[d]<4){
        ck(!odd(q),"permutation parity");control(m,x,t);checked[d]++;
    }
    all.push_back({(L(e)<<24)|code(x),t,B(d)});
}
bool inB(int i){return find(F[1].begin(),F[1].end(),i%8)!=F[1].end();}
void generate(P p,int last,int d){
    if(d==depth)return;
    for(int j=0;j<16;j++){
        if(d==1&&(cells::sameAxis[last][j]||(!audit&&!cells::leading[last][j])))continue;
        if(!audit&&d==2&&cells::sameAxis[last][j]&&!keepDouble[firstTurn][last][j])continue;
        if(cells::sameAxis[last][j]&&last%8>=j%8)continue;
        bool take=inB(j)&&!cells::sameAxis[last][j];
        if(d+1==depth&&!take)continue;
        auto q=prod(p,mv[j]);
        if(take){
            if(audit)add(q,d+1);
            else cells::transportMiddle(q,d+1,add);
        }
        generate(q,j,d+1);
    }
}
U rare;
struct Census {
    L rows=0,single=0,eligible=0,full=0,many=0,unique=0,keys=0,rareOK=0;
    L maxWidth=0,maxN=0;
    vector<array<L,stride>> planes;
    U widest=0;
    array<U,16> probes{};
    array<L,16> passed{};
    Census():planes(4){
        rare=min_element(table.degree.begin(),table.degree.end())-table.degree.begin();
        widest=*max_element(table.raw.begin(),table.raw.end());
        vector<U> order(columns);
        iota(order.begin(),order.end(),0);
        sort(order.begin(),order.end(),[](U i,U j){return tie(table.degree[i],i)<tie(table.degree[j],j);});
        copy_n(order.begin(),probes.size(),probes.begin());
        for(U j=0;j<columns;j++)for(int i=0;i<4;i++)
            if(table.weight[j]&(1U<<i))planes[i][j>>6]|=L(1)<<(j&63);
    }
    U count(const array<L,stride>& u){
        U n=0;
        for(U i=0;i<4;i++)
            for(U j=0;j<stride;j++)n+=__builtin_popcountll(u[j]&planes[i][j])<<i;
        return n;
    }
    void run(){
        sort(all.begin(),all.end(),[](auto x,auto y){return tie(x.tag,x.t,x.depth)<tie(y.tag,y.t,y.depth);});
        for(size_t start=0,end;start<all.size();start=end){
            L tag=all[start].tag;
            U mult=mass::multiplier(tag>>24),n=0;
            array<L,stride> result;
            bool hit=false;
            for(end=start;end<all.size()&&all[end].tag==tag;end++){
                auto t=all[end].t;
                if(end>start&&t==all[end-1].t)continue;
                if(n==1)copy_n(table.bits.data()+all[start].t*stride,stride,result.begin());
                if(n)for(U k=0;k<stride;k++)result[k]|=table.bits[t*stride+k];
                hit|=table.reaches(t,rare);
                ++n;
            }
            U w=n==1?table.raw[all[start].t]:count(result);
            L raw=L(end-start);
            rows+=mult;single+=mult*(n==1);many+=mult*raw;unique+=mult*n;
            maxWidth=max<L>(maxWidth,w);maxN=max<L>(maxN,n);
            keys+=L(mult)*w;eligible+=mult*(n*widest>=369600);
            rareOK+=mult*hit;full+=mult*(w==369600);
            ck((n*widest>=369600&&hit)||w<369600,"false exclusion");
            if(n*widest>=369600)for(U i=0;i<probes.size();i++){
                U j=probes[i];
                if(!((result[j>>6]>>(j&63))&1))break;
                passed[i]+=mult;
            }
        }
        cout<<"rare "<<rare<<" "<<table.degree[rare]<<" "<<table.weight[rare]<<" ";
        for(B v:table.rows[rare])cout<<int(v);
        cout<<endl;
        cout<<"scan "<<depth<<" "<<many<<" "<<unique<<" "<<keys<<endl;
        cout<<"rows "<<rows<<" "<<single<<" "<<eligible<<" "<<rareOK<<" "<<full<<endl;
        cout<<"max "<<maxN<<" "<<maxWidth<<endl;
        for(U i=0;i<probes.size();i++){
            auto j=probes[i];
            cout<<"probe "<<j<<" "<<table.degree[j]<<" "<<passed[i]<<" ";
            for(B v:table.rows[j])cout<<int(v);
            cout<<endl;
        }
    }
};
void run(){
    cells::elapsed();setup();table.build();table.report();
    cerr<<"table "<<cells::elapsed()<<endl;
    rightSide.clear();
    set<E> shared;
    for(auto r:rot)for(auto t:H[0].trits){
        auto v=prod(t,r);rightSide.push_back(v);shared.insert(edge(v));
    }
    ck(shared.size()==972,"AA trits and frames");
    mass::reduce=true;mass::maxd=0;mass::initialize();
    cells::prepareRotations();add(id,0);
    prepareDouble();
    for(int f:F[1])for(int m:{f,f+8}){firstTurn=m;add(mv[m],1);generate(mv[m],m,1);}
    cerr<<"generated "<<cells::elapsed()<<" entries "<<all.size()<<endl;
    cout<<"physical "<<accumulate(checked,checked+9,0U)<<" per_case "<<order<<endl;
    Census c;c.run();
    cerr<<"done "<<cells::elapsed()<<endl;
}
}
int main(int argc,char** argv)try{
    ck(argc==2||(argc==3&&string(argv[2])=="--audit"),"depth [--audit]");
    same::depth=stoi(argv[1]);same::audit=argc==3;
    ck(2<=same::depth&&same::depth<=8,"depth");
    same::run();
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
