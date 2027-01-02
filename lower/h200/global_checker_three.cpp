// Can three radius-8 balls cover the whole last checkerboard?
// Pick the first centre as identity. Test all possible pairs of the
// other centres. A triple is eliminated only by an explicit common miss.
#define CHECKER_PAIRS_LIBRARY
#include "global_checker_pairs.cpp"
namespace three {
using namespace pairs;
U conjugate[12][8];
using Bitset=vector<L>;
constexpr U words=N/64;
static_assert(words*64==N);
U representative(const Table& t,U y){
    U best=y;
    for(int k=0;k<12;k++){
        U p=0,q=0;
        for(B m:t.path[y])p=t.next[p][conjugate[k][m]];
        for(auto i=t.path[y].rbegin();i!=t.path[y].rend();i++)
            q=t.next[q][conjugate[k][*i^4]];
        ck(t.cost[p]==t.cost[y]&&t.cost[q]==t.cost[y],"rotation length");
        best=min(best,min(p,q));
    }
    return best;
}
void check(const Table& t,U seed){
    for(int k=0;k<12;k++)for(int j=0;j<8;j++){
        int u=F[1][j%4]+8*(j/4);
        P w=prod(prod(inv(rot[k]),mv[u]),rot[k]);
        U v=0;
        while(v<8&&w!=mv[F[1][v%4]+8*(v/4)])++v;
        ck(v<8,"rotated generator");conjugate[k][j]=v;
    }
    vector<U> reps;
    vector<U> labels(N);
    for(U y=0;y<N;y++){
        U r=labels[y]=representative(t,y);
        ck(r<=y && labels[r]==r,"incomplete representative set");
        if(y==r)reps.push_back(y);
    }
    // Exchanging the first two centres changes y into y^{-1} by
    // translation. It does not invert the third centre. Keep all N
    // possibilities there after choosing a representative for y.
    cout<<"representatives "<<reps.size()<<" third "<<N<<endl;
    vector<U> xs;
    for(int d=9;d<=11;d++)xs.insert(xs.end(),t.shell[d].begin(),t.shell[d].end());
    mt19937 rng(seed);
    for(U i=0;i<xs.size();i++)swap(xs[i],xs[i+rng()%(xs.size()-i)]);
    // For every sampled x outside the first ball, store all z for
    // which z*x is outside the third ball, with z the inverse centre.
    // Use the two independent factors for right multiplication.
    constexpr U tests=768;
    ck(xs.size()>=tests,"sample");
    vector<Bitset> miss(tests,Bitset(words));
    for(U i=0;i<tests;i++){
        U x=xs[i],trit[81];
        for(U a=0;a<81;a++){
            U v=a;
            for(B m:t.path[x])v=t.next[v][m];
            trit[a]=v%81;
        }
        for(U c=0;c<11520;c++){
            U start=c*81,v=start;
            for(B m:t.path[x])v=t.next[v][m];
            U off=(v/81)*81;
            for(U a=0;a<81;a++){
                U z=start+a;
                if(t.cost[off+trit[a]]>8)miss[i][z/64]|=L(1)<<(z%64);
            }
        }
        ck(miss[i][0]&1,"test point in first ball");
        for(U z=(7919*i)%997;z<N;z+=997){
            U v=z;
            for(B m:t.path[x])v=t.next[v][m];
            ck(((miss[i][z/64]>>(z%64))&1)==(t.cost[v]>8),"mask sample");
        }
    }
    // A row is eliminated only when every bit has a witness. For
    // rare remaining pairs, directly try the other points outside
    // the first ball. Any unresolved pair is a hard error.
    L fallbacks=0, touched=0;
    U most=0;
    vector<const L*> rows;rows.reserve(tests);
    for(U y:reps){
        rows.clear();
        for(auto& row:miss)if((row[y/64]>>(y%64))&1)rows.push_back(row.data());
        // Process contiguous groups of z so that all reads for the
        // initial probes fit together in cache.
        constexpr U chunk=20;
        static_assert(words%chunk==0);
        for(U j=0;j<words;j+=chunk){
            L seen[chunk]{};
            U used=0;
            for(auto row:rows){
                for(U q=0;q<chunk;q++)seen[q]|=row[j+q];
                used++;
                if(used%8==0){
                    L v=~L(0);
                    for(auto bits:seen)v&=bits;
                    if(v==~L(0))break;
                }
            }
            most=max(most,used);touched+=used;
            for(U q=0;q<chunk;q++){
                L rem=~seen[q];
                while(rem){
                    U z=(j+q)*64+__builtin_ctzll(rem);rem&=rem-1;
                    fallbacks++;
                    bool rejected=false;
                    for(U x:xs){
                        U p=y,r=z;
                        for(B m:t.path[x]){p=t.next[p][m];r=t.next[r][m];}
                        if(t.cost[p]>8&&t.cost[r]>8){rejected=true;break;}
                    }
                    if(!rejected)cout<<"possible triple "<<y<<" "<<z<<endl;
                    ck(rejected,"unresolved triple");
                }
            }
        }
    }
    cout<<"seed "<<seed<<" masks "<<tests<<" max_used "<<most<<" chunks "<<touched
        <<" fallback "<<fallbacks<<endl;
    cout<<"eliminated "<<L(reps.size())*N<<" covering 0"<<endl;
}
}
int main(int argc,char**argv)try{
    ck(argc<=2,"optional seed");setup();
    pairs::Table t(H[1]);
    three::check(t,argc==2?stoul(argv[1]):3723);
    return 0;
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
