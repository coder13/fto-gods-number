// Test just five AA columns by expanding their 648 even lifts.
// Includes ALL edge alignments. No 239.5M-permutation table build.
#define GLOBAL_CHECKER_CELLS_LIBRARY
#include "global_checker_cells.cpp"
#define GLOBAL_CHECKER_SAME_LIBRARY
#include "global_checker_same.cpp"

namespace probes {
using namespace same;
constexpr int K=5;
const array<string,K> wanted={"000111222333","321230103012","132023310201",
                              "213302031120","112003330221"};
vector<B> match;
E pre[16],post[16];
void prepare(){
    match.resize(even12);
    vector<E> h,hi;
    for(auto p:H[0].core){
        E a=restrictTo(p,Bset);
        ck(!odd(a),"parity");
        h.push_back(a);hi.push_back(back(a));
    }
    // Cancelling the corner action also removes a final frame. A
    // rotations of triples do not act on the opposite B centres.
    for(auto r:rot)ck(restrictTo(r,Bset)==h[H[0].index.at(corner(r))],"frame");
    for(int k=0;k<16;k++){
        pre[k]=hi[H[0].index.at(corner(mv[k]))];
        post[k]=restrictTo(mv[k],Bset);
        ck(!odd(post[k]),"move parity");
    }
    for(int j=0;j<K;j++){
        // Generate every p with S p equal to this target, using the
        // still-unused sites of each colour. No template index needed.
        U count=0,n=0,entries=0;E p{};
        auto visit=[&](auto&& self,int i,U used)->void{
            if(i==12){
                if(odd(p))return;
                count++;
                if(match[rankEven(p)]&(1<<j))return;
                ++n;
                for(U a=0;a<order;a++){
                    E v=product(h[a],product(p,hi[a]));
                    B& m=match[rankEven(v)];
                    if(!(m&(1<<j)))entries++;
                    m|=1<<j;
                }
                return;
            }
            int row=wanted[j][i]-'0';
            for(int k=3*row;k<3*row+3;k++)if(!(used>>k&1)){
                p[i]=k;self(self,i+1,used|(1<<k));
            }
        };
        visit(visit,0,0);
        ck(count==648,"even lifts");
        cout<<"target "<<j<<" "<<wanted[j]<<" "<<n<<" "<<entries<<endl;
    }
}
struct Head {U e,link;};
struct Link {U slot,next;};
mass::Table<Head> addresses;
vector<Link> links{{0,0}};
vector<P> rightBack;
vector<U> ties;
mass::Table<B> covered;
Head locate(E x){
    L key=mass::pack(leftmin(x));
    if(auto i=addresses.find(key);i!=addresses.end())return i->second;
    E best{};best.fill(99);
    for(auto& y:rightSide){
        E z;
        for(int i=0;i<12;i++)z[i]=x[y[24+i]-24];
        best=min(best,leftmin(z));
    }
    U e=ties.size(),n=0;
    for(U j=0;j<rightSide.size();j++){
        E z;
        for(int i=0;i<12;i++)z[i]=best[rightSide[j][i+24]-24];
        auto k=mass::pack(leftmin(z));
        auto& a=addresses.try_emplace(k,Head{e,0}).first->second;
        ck(a.e==e,"alignment collision");
        links.push_back({j,a.link});a.link=links.size()-1;
        n+=k==key;
    }
    ck(n==1||n==3||n==9||n==81,"alignment count");
    ties.push_back(n);
    return addresses.at(key);
}
L screened[9]{},hits[9][K]{};
U checks=0;
int maxd;
void put(P m,B mask){
    auto a=locate(edge(m));
    U n=0;
    for(U i=a.link;i;i=links[i].next){
        const auto& y=rightBack[links[i].slot];
        U x=0;
        for(auto k:A){
            B color=sol[m[y[k]]];
            int j=0;while(j<4&&color!=sol[A[3*j]])++j;
            ck(j<4,"bad colour");
            x=(x<<2)|j;
        }
        covered[(L(a.e)<<24)|x]|=mask;
        ++n;
    }
    ck(n==ties[a.e],"omitted tie");
}
void process(P m,E p,int d){
    B mask=match[rankEven(p)];
    U copies=d>=2?12:1;
    screened[d]+=copies;
    for(int i=0;i<K;i++)if(mask>>i&1)hits[d][i]+=copies;
    if(d<=4||(screened[d]%12348==0)){
        // Independently take the physical centre permutation and undo
        // the corners on the right. The two products are conjugate.
        P c=H[0].core[H[0].index.at(corner(m))];
        ck(restrictTo(prod(inv(c),m),Bset)==p,"online projection");
        ck(match[rankEven(restrictTo(prod(m,inv(c)),Bset))]==mask,"support");
        ++checks;
    }
    if(!mask)return;
    if(d>=2)for(U i=0;i<12;i++)put(prod(prod(cells::inverseR[i],m),rot[i]),mask);
    else put(m,mask);
}
bool inB(int i){return find(F[1].begin(),F[1].end(),i%8)!=F[1].end();}
void walk(P m,E p,int last,int d){
    if(d==maxd)return;
    for(int j=0;j<16;j++){
        if(d==1&&!cells::leading[last][j])continue;
        if(d==2&&cells::sameAxis[last][j]&&!keepDouble[firstTurn][last][j])continue;
        if(cells::sameAxis[last][j]&&last%8>=j%8)continue;
        bool take=inB(j)&&!cells::sameAxis[last][j];
        if(!take&&d+1==maxd)continue;
        P u=prod(m,mv[j]);
        E q=product(pre[j],product(p,post[j]));
        if(take)process(u,q,d+1);
        walk(u,q,j,d+1);
    }
}
void run(){
    cells::elapsed();setup();prepare();
    rightSide.clear();
    for(auto r:rot)for(auto t:H[0].trits){
        P v=prod(t,r);rightSide.push_back(v);rightBack.push_back(inv(v));
    }
    cells::prepareRotations();
    addresses.reserve(2956800);links.reserve(3584*972+1);covered.reserve(1000000);
    cerr<<"setup "<<cells::elapsed()<<endl;
    process(id,one,0);
    prepareDouble();
    for(int f:F[1])for(int m:{f,f+8}){firstTurn=m;
        E p=product(pre[m],post[m]);process(mv[m],p,1);walk(mv[m],p,m,1);
    }
    cerr<<"scan "<<cells::elapsed()<<endl;
    L want[9]={1,8,48,576};
    for(int d=0;d<=maxd;d++){
        if(d>=4)want[d]=12*(want[d-1]+want[d-2]);
        ck(screened[d]==want[d],"middle census");
        cout<<"depth "<<d<<" "<<screened[d];
        for(auto x:hits[d])cout<<" "<<x;
        cout<<endl;
    }
    cout<<"checks "<<checks<<" addresses "<<addresses.size()<<endl;
    map<U,array<L,1<<K>> counts;
    for(auto [key,mask]:covered)counts[ties[key>>24]][mask]++;
    for(const auto& [t,row]:counts){
        cout<<"mask "<<t;
        for(int k=1;k<(1<<K);k++)cout<<" "<<row[k];
        cout<<endl;
    }
    cerr<<"done "<<cells::elapsed()<<endl;
}
}
#ifndef GLOBAL_CHECKER_PROBES_LIBRARY
int main(int argc,char** argv)try{
    ck(argc==2,"depth");probes::maxd=stoi(argv[1]);
    ck(probes::maxd>=2&&probes::maxd<=8,"bad depth");probes::run();
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
#endif
