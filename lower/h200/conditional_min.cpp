// Exact unrestricted normal walks of length 0..depth. Reuse native input
// and corner transitions only. The projection is a heuristic, never a bound.
#define main unused_corner_walk_main
#include "corner_walk.cpp"
#undef main
using Count=__int128_t; // <= 12 * sum(16^d, d=0..23)
using Eight=array<Count,8>;
void decimal(Count x){
    if(x<0)throw runtime_error("negative walk count");
    if(x>=10)decimal(x/10);
    cout<<char('0'+x%10);
}
void emit(int k,int depth){
    vector<Eight> a(N*D),b(N*D);
    vector<Count> total(N*D);
    int pull[D][16];
    for(int j=0;j<D;++j)for(int m=0;m<16;++m)
        pull[j][m]=toSlot[moves[m^8][part[k][j]]-24];
    for(int r=0;r<12;++r)for(int j=0;j<D;++j)
        if(goal[r][part[k][j]]==target[k]){
            int i=goalCorner[r]*D+j;
            a[i].fill(1);
            total[i]=1;
        }
    for(int d=1;d<=depth;++d){
        for(int i=0;i<N;++i)for(int j=0;j<D;++j){
            Eight v;
            Count sum=0;
            for(int m=0;m<8;++m){
                v[m]=a[nextCorner[i][m]*D+pull[j][m]][m]
                    +a[nextCorner[i][m+8]*D+pull[j][m+8]][m];
                sum+=v[m];
            }
            total[i*D+j]+=sum;
            for(int m=0;m<8;++m){
                Count x=sum;
                for(int q=0;q<8;++q)if(!allow[m][q])x-=v[q];
                b[i*D+j][m]=x;
            }
        }
        a.swap(b);
    }
    for(auto x:total){decimal(x);cout<<'\n';}
}
int main(){
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    init();
    int depth;
    if(!(cin>>depth)||depth<0||depth>23)throw runtime_error("depth");
    for(int i=0;i<16;++i)for(int j=0;j<16;++j)
        if(allow[i][j]!=allow[i%8][j%8])throw runtime_error("direction matters");
    for(int k=0;k<3;++k)emit(k,depth);
}
