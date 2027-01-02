// Count distinct starts reachable by short middles in a 229.9B
// position subset. Also retain the counts before deduplication.
#include <fstream>
#include <cstring>
#include <bitset>
#include <unordered_map>
#define GLOBAL_CHECKER_PROBES_LIBRARY
#include "global_checker_same_probes.cpp"
namespace both {
using namespace same;
constexpr U bad=65535;
vector<same::Key> indexA,indexB;
vector<E> normalB,otherB;
vector<P> Y;
U prefix[order][12];
B cost[2][order][81];
L mids[2][9]{},valid[2][9]{},ways[2][9]{},fits[2][9]{};
U tested[2][9]{};
int limit;
bool direct;
bool high;
struct Act {P p,c;};
struct Orbit {U min=order;vector<Act> maps;};
Orbit orb[order];
bitset<239500800> eligible;
unordered_map<U,vector<B>> leftOptions;
unordered_set<L> recorded;
bool possible(const P& m,int g,U b,U y){
    if(!high)return true;
    if(orb[y].maps.size()<4)return false;
    E q;
    for(int j=0;j<12;j++)q[j]=m[H[g].trits[b][24+j]]-24;
    return eligible[rankEven(q)];
}
int which=1;
const char *savePaths=nullptr;
array<int,8> middle{};
map<L,pair<P,vector<int>>> paths;
vector<L> seen,merged;
// Bound memory in the full, symmetry-unpruned control. A key can
// appear once for each order type. Keep both until the final tally.
void flush(){
    sort(seen.begin(),seen.end());
    seen.erase(unique(seen.begin(),seen.end()),seen.end());
    vector<L> next;
    next.reserve(merged.size()+seen.size());
    set_union(merged.begin(),merged.end(),seen.begin(),seen.end(),back_inserter(next));
    merged.swap(next);seen.clear();
}
struct Totals {
    L groups[4]{},positions[4]{};
    void add(int mask,U n){groups[mask]++;positions[mask]+=n;}
    void show(const char* tag){
        for(int g=1;g<=3;g++)cout<<tag<<" "<<g<<" "<<groups[g]<<" "<<positions[g]<<endl;
    }
};
set<L> known;
L fromBook[49]{},hit[49]{},common[49]{};
pair<L,U> canonical(U y,const E& e){
    const auto& o=orb[y];
    L best=~L(0);U count=0;
    for(auto& r:o.maps){
        L a=L(o.min)<<48;
        L v=0;
        for(int i=0;i<12;i++)v=(v<<4)|(r.c[e[r.p[i+24]-24]]-24);
        a|=v;
        if(a<best){best=a;count=1;}
        else count+=a==best;
    }
    ck(count&&48%count==0,"nonintegral orbit");
    return {best,48/count};
}
void actions(){
    map<C,U> corners;map<array<B,24>,U> centres;
    for(U y=0;y<order;y++){
        corners.emplace(corner(Y[y]),y);
        C r;copy_n(Y[y].begin()+36,24,r.begin());centres.emplace(r,y);
    }
    ck(corners.size()==order&&centres.size()==order,"target injection");
    L fixed=0;
    vector<Act> all;
    for(U a=0;a<576;a++){
        Act r;cin.read((char*)&r,sizeof r);
        if(high)all.push_back(r);
        U edgeFixed=0;cin.read((char*)&edgeFixed,4);
        ck(bool(cin),"action input");
        U fixedY=0;
        for(U y=0;y<order;y++){
            P image=prod(r.c,prod(Y[y],r.p));
            U z=corners.at(corner(image));
            ck(equal(image.begin()+36,image.end(),Y[z].begin()+36),"target invariance");
            fixedY+=y==z;
            auto& o=orb[y];
            if(z<o.min){o.min=z;o.maps.clear();}
            if(z==o.min)o.maps.push_back(r);
        }
        fixed+=L(fixedY)*edgeFixed;
    }
    ck(fixed%576==0,"fixed sum");
    U k=0;cin.read((char*)&k,4);
    ck(k==11884,"wrong ledger snapshot");
    L mass=0;
    for(U i=0;i<k;i++){
        E e;C r;
        cin.read((char*)&e,12);cin.read((char*)&r,24);ck(bool(cin),"body");
        if(auto it=centres.find(r);it!=centres.end()){
            auto [key,w]=canonical(it->second,e);
            ck(known.insert(key).second,"duplicate family");mass+=w;++fromBook[48/w];
        }
    }
    if(high){
        U n=0;cin.read((char*)&n,4);
        ck(n==125,"high edge list");
        set<E> edges;
        for(U i=0;i<n;i++){
            E e;cin.read((char*)&e,12);
            auto check=e;sort(check.begin(),check.end());
            ck(bool(cin)&&check==edge(id)&&!odd(e),"bad high edge");
            for(auto& r:all){
                E t;
                for(U j=0;j<12;j++)t[j]=r.c[e[r.p[j+24]-24]];
                edges.insert(t);
            }
        }
        ck(edges.size()==86*144+17*96+13*72+4*48+2*36+24+2*12,"missing edges");
        leftOptions.reserve(1000000);
        for(U a=0;a<81;a++){
            auto back=inv(H[0].trits[a]);
            for(auto& e:edges){
                E t;
                for(U j=0;j<12;j++)t[j]=back[e[j]]-24;
                U key=rankEven(t);
                eligible.set(key);
                leftOptions[key].push_back(a);
            }
        }
        ck(leftOptions.size()==eligible.count(),"left option mismatch");
        cout<<"high_edges "<<edges.size()<<" "<<eligible.count()<<endl;
    }
    cout<<"population "<<fixed/576<<" "<<L(239500800)*order/12<<endl;
    cout<<"known "<<known.size()<<" "<<mass<<endl;
    seen.reserve(high?100000:limit>=8?55000000:(direct&&limit==7?100000000:10000000));
}
void summarize(const char* out){
    if(!merged.empty()){flush();seen.swap(merged);}
    else sort(seen.begin(),seen.end());
    Totals total,overlap;
    ofstream f;
    if(out)f.open(out,ios::binary);
    L digest=0;
    for(size_t i=0;i<seen.size();){
        L key=seen[i]>>1;U mask=0;
        do{mask|=1U<<(seen[i]&1);++i;}while(i<seen.size()&&(seen[i]>>1)==key);
        E e;for(int j=0;j<12;j++)e[j]=24+((key>>(44-4*j))&15);
        auto [test,w]=canonical(key>>48,e);
        ck(key==test,"noncanonical state");
        total.add(mask,w);
        ++hit[48/w];
        if(known.count(key)){overlap.add(mask,w);++common[48/w];}
        L record=(key<<2)|mask;
        digest=digest*1000003+record;
        if(out)f.write((char*)&record,sizeof record);
    }
    if(out){f.close();ck(bool(f),"index output");}
    total.show("covered");overlap.show("overlap");
    for(U i=1;i<=48;i++)if(hit[i]||fromBook[i])
        cout<<"tier "<<i<<" "<<fromBook[i]<<" "<<hit[i]<<" "<<common[i]<<endl;
    cout<<"checksum "<<digest<<endl;
}
void prepare(){
    indexA.assign(1<<24,bad);indexB.assign(1<<24,bad);
    U z=order;
    for(U i=1;i<order;i++){
        auto& p=H[0].core[i];bool ok=true;
        for(int j=0;j<8;j++){
            auto& q=H[0].core[H[0].arcs[0][j]];
            if(prod(p,q)!=prod(q,p)){ok=false;break;}
        }
        if(ok){ck(z==order&&prod(p,p)==id,"central involution");z=i;}
    }
    ck(z<order,"no involution");
    auto v=H[0].core[which?z:0],t=lift(v);
    for(U i=0;i<order;i++){
        P a=H[0].core[i],b=lift(a);
        normalB.push_back(colors(prod(sol,a),Bset));
        auto row=colors(prod(prod(sol,v),a),Bset);
        otherB.push_back(row);
        auto& ia=indexA[code(colors(prod(prod(sol,t),b),A))];
        auto& ib=indexB[code(row)];
        ck(ia==bad&&ib==bad,"visible lift");ia=ib=i;
        auto r=prod(sol,a);
        for(auto j:A)r[j]=sol[t[b[j]]];
        for(auto j:Bset)r[j]=sol[v[a[j]]];
        Y.push_back(r);
        partial_sum(H[0].hist[i].begin(),H[0].hist[i].end(),prefix[i]);
    }
    E wanted;
    for(int i=0;i<12;i++)wanted[i]=probes::wanted[which][i]-'0';
    ck(otherB[0]==wanted,"wrong probe");
    for(int g=0;g<2;g++){
        memset(cost[g],255,sizeof cost[g]);
        vector<U> q{0};cost[g][0][0]=0;
        for(U i=0;i<q.size();i++){
            U c=q[i]/81,a=q[i]%81;
            for(int j=0;j<8;j++){
                U f=array<U,4>{1,3,9,27}[j%4],u=a/f%3;
                U b=a-f*u+f*((u+1+j/4)%3),y=H[g].arcs[c][j];
                auto& d=cost[g][y][b];
                if(d==255){d=cost[g][c][a]+1;q.push_back(81*y+b);}
            }
        }
        ck(q.size()==933120,"distance table");
        for(U c=0;c<order;c++){
            array<int,12> test{};
            for(U a=0;a<81;a++)++test.at(cost[g][c][a]);
            ck(test==H[g].hist[c],"distance mismatch");
        }
    }
    for(auto r:rot)ck(restrictTo(lift(r),A)==restrictTo(r,A),"A frame");
    cout<<"central ";for(B i:corner(v))cout<<char('a'+i);
    cout<<" A ";for(auto i:A)cout<<int(Y[0][i]);
    cout<<" B ";for(auto i:Bset)cout<<int(Y[0][i]);
    cout<<endl;
}
void appendEnd(int g,U c,U a,vector<int>& solution){
    while(cost[g][c][a]){
        bool found=false;
        for(int j=0;j<8;j++){
            U f=array<U,4>{1,3,9,27}[j%4],u=a/f%3;
            U b=a-f*u+f*((u+1+j/4)%3),y=H[g].arcs[c][j];
            if(cost[g][y][b]+1==cost[g][c][a]){
                solution.push_back(F[g][j%4]+8*(j/4));
                a=b;c=y;found=true;break;
            }
        }
        ck(found,"missing downhill step");
    }
    ck(!c&&!a,"wrong end");
}
void witness(L key,U y,const E& e,int d,int g,U c,U a,U r,U b){
    if(paths.count(key)||known.count(key))return;
    P start=Y[y];
    copy(e.begin(),e.end(),start.begin()+24);
    vector<int> s;
    appendEnd(g,r,b,s);
    for(int i=d;i--;)s.push_back(middle[i]^8);
    appendEnd(0,c,a,s);
    P check=start;
    for(int i:s)check=prod(check,mv[i]);
    ck(check==sol&&s.size()<=23,"solution replay");
    paths.emplace(key,make_pair(start,s));
}
void finish(int g,int d,U copies,const P& m,U c,U k,U y,U b){
    // y = c * m0 * right.  k = c * m0.
    auto dest=prod(inv(H[0].core[k]),H[0].core[y]);
    U r=H[g].index.at(corner(dest));
    int remain=23-d-cost[g][r][b];
    U n=remain<0?0:prefix[c][min(11,remain)];
    ways[g][d]+=L(copies)*81;
    fits[g][d]+=L(copies)*n;
    if(n){
        if(direct&&limit>=8&&seen.size()>=50000000)flush();
        // The first trit only changes edges. Check every successful
        // representative's other 48 slots in the physical model.
        auto model=prod(prod(sol,H[0].core[c]),prod(m,prod(H[g].core[r],H[g].trits[b])));
        ck(corner(model)==corner(Y[y])&&equal(model.begin()+36,model.end(),Y[y].begin()+36),
           "positive replay");
        auto q=edge(prod(m,H[g].trits[b]));
        U counted=0;
        auto visit=[&](U a){
            if(cost[0][c][a]>remain)return;
            E e;
            for(int i=0;i<12;i++)e[i]=H[0].trits[a][q[i]];
            auto [key,w]=canonical(y,e);
            if(!high||(w<=12&&recorded.insert((key<<1)|g).second))seen.push_back((key<<1)|g);
            if(savePaths&&w<=12)witness(key,y,e,d,g,c,a,r,b);
            ++counted;
        };
        if(high){
            E u=q;
            for(auto& x:u)x-=24;
            for(U a:leftOptions.at(rankEven(u)))visit(a);
        }else{
            for(U a=0;a<81;a++)visit(a);
            ck(counted==n,"budget mismatch");
        }
    }
    if(tested[g][d]<8){
        auto end=prod(H[g].core[r],H[g].trits[b]);
        U cnt=0;
        set<E> distinct;
        for(U a=0;a<81;a++){
            P p=prod(prod(prod(H[0].core[c],H[0].trits[a]),m),end);
            P z=prod(sol,p);
            ck(corner(z)==corner(Y[y])&&colors(z,A)==colors(Y[y],A)&&
               colors(z,Bset)==colors(Y[y],Bset),"not a target");
            distinct.insert(edge(p));
            cnt+=cost[0][c][a]+d+cost[g][r][b]<=23;
        }
        ck(cnt==n&&distinct.size()==81,"trit audit");tested[g][d]++;
    }
}
void process(const P& m,const E& p,int d,int last){
    U copies=direct||d<2?1:12;
    // AA. The normalized B row requires S V(k) p = S V(z k).
    if(!d||probes::inB(last)){
        mids[0][d]+=copies;
        if(probes::match[rankEven(p)]&(1<<which)){
            U count=0;
            auto mi=inv(m);
            vector<pair<U,U>> endings;
            for(U b=0;b<81;b++){
                U y=indexA[code(colors(prod(prod(sol,m),H[0].trits[b]),A))];
                if(y!=bad&&possible(m,0,b,y))endings.emplace_back(y,b);
            }
            if(high&&d&&endings.empty()){valid[0][d]+=copies;return;}
            for(U k=0;k<order;k++)if(product(normalB[k],p)==otherB[k]){
                ++count;
                U c=H[0].index.at(corner(prod(H[0].core[k],mi)));
                for(auto [y,b]:endings)finish(0,d,copies,m,c,k,y,b);
            }
            ck(count>0,"unliftable probe");
            valid[0][d]+=copies;
        }
    }
    // AB. The right pure corner cancels from the condition on A.
    // Therefore the visible A row determines k uniquely before B trits.
    if(!d||!probes::inB(last)){
        mids[1][d]+=copies;
        auto s=prod(sol,m);
        U k=indexA[code(colors(s,A))];
        if(k==bad)return;
        valid[1][d]+=copies;
        U c=H[0].index.at(corner(prod(H[0].core[k],inv(m))));
        auto x=prod(prod(sol,H[0].core[c]),m);
        for(U b=0;b<81;b++){
            U y=indexB[code(colors(prod(x,H[1].trits[b]),Bset))];
            if(y!=bad&&possible(m,1,b,y))finish(1,d,copies,m,c,k,y,b);
        }
    }
}
// Both AA and AB require any nonempty middle to begin on B.
// They differ by the side of the final singleton.
void generate(P m,E p,int last,int d){
    if(d==limit)return;
    for(int j=0;j<16;j++){
        if(d==1&&(cells::sameAxis[last][j]||(!direct&&!cells::leading[last][j])))continue;
        if(!direct&&d==2&&cells::sameAxis[last][j]&&!keepDouble[firstTurn][last][j])continue;
        if(cells::sameAxis[last][j]&&last%8>=j%8)continue;
        middle[d]=j;
        P u=prod(m,mv[j]);
        E q=product(probes::pre[j],product(p,probes::post[j]));
        if(!cells::sameAxis[last][j])process(u,q,d+1,j);
        generate(u,q,j,d+1);
    }
}
void run(const char* out){
    cells::elapsed();setup();probes::prepare();cells::prepareRotations();prepareDouble();prepare();
    actions();
    process(id,one,0,0);
    for(int f:F[1])for(int m:{f,f+8}){
        firstTurn=middle[0]=m;
        auto p=product(probes::pre[m],probes::post[m]);
        process(mv[m],p,1,m);generate(mv[m],p,m,1);
    }
    L counts[9]={1,8,48,576};
    for(int d=0;d<=limit;d++){
        if(d>=4)counts[d]=12*(counts[d-1]+counts[d-2]);
        for(int g=0;g<2;g++){
            ck(mids[g][d]==(g&&d==1?0:counts[d]),"middle count");
            cout<<"mass "<<g<<" "<<d<<" "<<mids[g][d]<<" "<<valid[g][d]<<" "
                <<ways[g][d]<<" "<<fits[g][d]<<" "<<tested[g][d]<<endl;
        }
    }
    cerr<<"before sort "<<cells::elapsed()<<" records "<<seen.size()<<endl;
    summarize(out);
    if(savePaths){
        ofstream f(savePaths);
        const char *hex="0123456789abcdef";
        L n=0;
        for(const auto& [key,v]:paths){
            f<<"route"<<which<<"-"<<key<<"\t";
            for(auto x:v.first)f<<hex[x>>4]<<hex[x&15];
            f<<"\t";
            for(auto m:v.second)f<<hex[m];
            f<<"\n";
        }
        for(int i=4;i<=48;i++)n+=hit[i]-common[i];
        f.close();
        ck(bool(f)&&n==paths.size(),"path count");
    }
    cerr<<"seconds "<<cells::elapsed()<<endl;
}
}
#ifndef GLOBAL_CHECKER_DOUBLE_LIBRARY
int main(int argc,char**argv)try{
    ck(argc>=2&&argc<=5,"depth [--direct|output|-] [solutions.tsv [--aligned-high|--opposite-high]]");
    both::limit=stoi(argv[1]);
    both::direct=argc>=3&&string(argv[2])=="--direct";
    if(argc>=4)both::savePaths=argv[3];
    if(argc==5){
        both::high=true;
        ck(string(argv[4])=="--aligned-high"||string(argv[4])=="--opposite-high","unknown row");
        both::which=string(argv[4])=="--opposite-high";
    }
    ck(both::limit>=2&&both::limit<=8,"depth");
    both::run(argc>=3&&!both::direct&&string(argv[2])!="-"?argv[2]:nullptr);
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
#endif
