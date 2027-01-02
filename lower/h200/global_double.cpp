// Checkerboard H, priced composite b a b^-1. Compare whole H g H sets
// by separating the two disjoint factors of H. No puzzle census credits.
#define main volume_main
#include "six_axis_volume.cpp"
#undef main
#include <string>
using namespace std;
static vector<P> macros(int side){
    vector<P> out;
    for(int i:F[side])for(int j:F[1-side])
        for(int a:{i,i+8})for(int b:{j,j+8})
            if(prod(mv[a],mv[b])!=prod(mv[b],mv[a]))
                out.push_back(prod(prod(mv[b],mv[a]),mv[b^8]));
    ck(out.size()==48 && set<P>(out.begin(),out.end()).size()==48,"conjugates");
    return out;
}
struct Factor {
    P key;
    vector<pair<int,int>> ties;
};
// For T, choose the least two-sided image on edges and own centers.
// For K, normalize corners to identity, then minimize the other centers.
static Factor normalize(P x,int side,bool trit){
    auto& h=H[side];
    auto& v=trit?h.trits:h.core;
    for(int i=trit?0:24;i<(trit?24:36);i++)x[i]=i;
    for(int k:(trit?(side?A:Bset):(side?Bset:A)))x[k]=k;
    Factor ans{x,{}};
    auto offer=[&](P p,int a,int b){
        if(ans.ties.empty()||p<ans.key)ans={p,{}};
        if(p==ans.key)ans.ties.emplace_back(a,b);
    };
    for(int a=0;a<int(v.size());a++){
        P y=prod(v[a],x);
        if(trit)for(int b=0;b<int(v.size());b++)offer(prod(y,v[b]),a,b);
        else {
            int b=h.index.at(corner(inv(y)));
            offer(prod(y,v.at(b)),a,b);
        }
    }
    return ans;
}
constexpr int N=933120;
P element(Group& h,int x){return prod(h.core[x/81],h.trits[x%81]);}
vector<int> costs(Group& h){
    vector<int> q{0},d(N,-1);d[0]=0;
    for(int i=0;i<int(q.size());i++){
        int v=q[i],c=v/81,a=v%81;
        for(int j=0;j<8;j++){
            int f=array<int,4>{1,3,9,27}[j%4],dig=(a/f)%3;
            int w=81*h.arcs[c][j]+a+((dig+1+j/4)%3-dig)*f;
            if(d[w]<0){q.push_back(w);d[w]=d[v]+1;}
        }
    }
    ck(q.size()==N,"missing action");
    return d;
}
using ProfileKey=array<B,36>;
using Links=vector<pair<int,int>>;
vector<ProfileKey> profiles(Group& h,Links& links,bool left){
    auto d=costs(h);
    vector<ProfileKey> p(N);
    vector<int> first(N);
    vector<bool> keep(N,true);
    map<E,int> index;
    for(int j=0;j<81;j++)index[edge(h.trits[j])]=j;
    for(int i=0;i<36;i++){
        int a=left?links[i].first:links[i].second;
        auto mul=[&](P v,P w){return left?prod(v,w):prod(w,v);};
        int t[81];
        for(int j=0;j<81;j++)t[j]=index.at(edge(mul(h.trits[j],h.trits[a%81])));
        for(int j=0;j<N/81;j++){
            int k=h.index.at(corner(mul(h.core[j],h.core[a/81])));
            for(int l=0;l<81;l++){
                int b=j*81+l,w=k*81+t[l];
                p[b][i]=d[w];
                if(i==0)first[b]=w;
                // For fixed g, all 18 decompositions have distinct
                // left factors. Keep just the least of those factors.
                else if(left && i<18 && w<first[b])keep[b]=false;
            }
        }
    }
    vector<ProfileKey> result;
    for(int i=0;i<N;i++)if(keep[i])result.push_back(p[i]);
    ck(result.size()==(left?N/18:N),"transversal");
    return result;
}
// Tiling lets a full set of shifted costs stay in L1 cache. Each
// (left representative, right action) represents a different action.
void count(const vector<ProfileKey>& l,const vector<ProfileKey>& r){
    constexpr int W=192;
    static_assert(N%W==0);
    array<L,26> hist{};
    for(int j=0;j<N;j+=W){
        alignas(64) B tile[36][W],best[W];
        for(int i=0;i<36;i++)for(int k=0;k<W;k++)tile[i][k]=r[j+k][i];
        for(auto& x:l){
            fill_n(best,W,255);
            for(int i=0;i<36;i++)for(int k=0;k<W;k++)
                best[k]=min(best[k],B(x[i]+tile[i][k]));
            for(int k=0;k<W;k++)hist[best[k]+3]++;
        }
    }
    ck(accumulate(hist.begin(),hist.end(),L(0))==L(N)*N/18,"size");
    cout<<"one_class";for(auto n:hist)cout<<" "<<n;cout<<endl;
}
int main(){
    setup();
    for(int side:{0,1}){
        auto gen=macros(side);
        map<P,Links> classes;
        for(int j=0;j<int(gen.size());j++){
            auto t=normalize(gen[j],side,true),k=normalize(gen[j],side,false);
            auto z=prod(t.key,k.key);
            ck(z!=id,"inside subgroup");
            ck(t.ties.size()==9 && k.ties.size()==2,"stabilizer");
            for(auto [a,b]:t.ties)for(auto [c,d]:k.ties){
                int l=c*81+a,r=d*81+b;
                ck(prod(prod(element(H[side],l),gen[j]),element(H[side],r))==z,"link");
                classes[z].emplace_back(l,r);
            }
        }
        cout<<"classes "<<side<<" "<<classes.size()<<endl;
        for(auto& [z,links]:classes)ck(links.size()==36,"multiplicity");
        if(!side){
            auto& links=classes.begin()->second;
            auto l=profiles(H[side],links,true),r=profiles(H[side],links,false);
            cout<<"transversal "<<l.size()<<" "<<r.size()<<endl;
            count(l,r);
        }
    }
}
