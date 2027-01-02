// Maximum overlap of two balls in the checkerboard subgroup, by separation.
// Compute both directions. A mixed-radius overlap need not be symmetric.
#define CHECKER_PAIRS_LIBRARY
#include "global_checker_pairs.cpp"

namespace profile {
using namespace pairs;
using Grid=array<array<U,12>,12>;
Grid cap[12]{},arg[12]{},covers[12]{};
U sizeByRep[N]{};
U invByRep[N]{};
U ball[12]{};
U sums[81][81];
U parent[11520],via[11520];
void prepare(){
    partial_sum(H[1].total.begin(),H[1].total.end(),ball);
    for(U i=0;i<81;i++)for(U j=0;j<81;j++){
        auto p=prod(H[1].trits[i],H[1].trits[j]);
        auto v=find(H[1].trits.begin(),H[1].trits.end(),p)-H[1].trits.begin();
        ck(v<81,"trit closure");sums[i][j]=v;
    }
    U last=0;
    for(U i=0;i<11520;i++)for(U j=0;j<8;j++){
        U k=H[1].arcs[i][j];
        if(k>last){
            ck(k==last+1&&i<k,"BFS order");
            parent[k]=i;via[k]=j;last=k;
        }
    }
    ck(last==11519,"incomplete core");
}
void orbits(const Table& t){
    U rotate[12][8];
    for(int k=0;k<12;k++)for(int j=0;j<8;j++){
        int f=F[1][j%4]+8*(j/4);
        P p=prod(prod(inv(rot[k]),mv[f]),rot[k]);
        U i=0;
        while(i<8&&p!=mv[F[1][i%4]+8*(i/4)])++i;
        ck(i<8,"conjugacy");rotate[k][j]=i;
    }
    vector<U> owner(N,N);
    U n=0;
    for(U y=0;y<N;y++)if(owner[y]==N){
        n++;
        for(int rev=0;rev<2;rev++)for(auto& row:rotate){
            U v=0;
            if(!rev)for(auto j:t.path[y])v=t.next[v][row[j]];
            else for(auto it=t.path[y].rbegin();it!=t.path[y].rend();++it)
                v=t.next[v][row[*it]^4];
            ck(t.cost[v]==t.cost[y],"class length");
            if(owner[v]==N){
                owner[v]=y;
                ++(rev?invByRep[y]:sizeByRep[y]);
            }
            ck(owner[v]==y,"overlapping tiling");
        }
    }
    ck(n==39464,"class count");
    cout<<"classes "<<n<<endl;
}

Grid measure(const Table& t,U y){
    const auto& h=H[1];
    U c[11520];c[0]=y/81;
    for(U i=1;i<11520;i++)c[i]=h.arcs[c[parent[i]]][via[i]];
    auto* s=sums[y%81];
    const B* d=t.cost.data();
    U freq[4][256]{};
    for(U i=0;i<11520;i++){
        const B *a=d+81*i,*b=d+81*c[i];
        for(int k=0;k<80;k+=4){
            ++freq[0][16*a[k]+b[s[k]]];
            ++freq[1][16*a[k+1]+b[s[k+1]]];
            ++freq[2][16*a[k+2]+b[s[k+2]]];
            ++freq[3][16*a[k+3]+b[s[k+3]]];
        }
        ++freq[0][16*a[80]+b[s[80]]];
    }
    Grid z{};
    for(int i=0;i<12;i++)for(int j=0;j<12;j++){
        for(int k=0;k<4;k++)z[i][j]+=freq[k][16*i+j];
        if(j)z[i][j]+=z[i][j-1];
    }
    for(int i=1;i<12;i++)for(int j=0;j<12;j++)z[i][j]+=z[i-1][j];
    for(int i=0;i<12;i++)
        ck(z[i][11]==ball[i]&&z[11][i]==ball[i],"marginal mismatch");
    return z;
}
// Use the transition table directly for independent controls.
void direct(const Table& t,U y,const Grid& want){
    Grid check{};
    for(U x=0;x<N;x++){
        U z=y;
        for(B m:t.path[x])z=t.next[z][m];
        ++check[t.cost[x]][t.cost[z]];
    }
    for(U i=0;i<12;i++)for(U j=0;j<12;j++){
        U n=0;
        for(U a=0;a<=i;a++)for(U b=0;b<=j;b++)n+=check[a][b];
        ck(want[i][j]==n,"direct profile mismatch");
    }
}
void compute(const Table& t){
    U seen[12]{},tests=0;
    L checksum[12][12]{};
    auto start=chrono::steady_clock::now();
    for(U y=0;y<N;y++)if(sizeByRep[y]){
        Grid z=measure(t,y);
        U k=t.cost[y],back=0;
        for(auto it=t.path[y].rbegin();it!=t.path[y].rend();++it)back=t.next[back][*it^4];
        if(!seen[k]){direct(t,y,z);tests++;}
        seen[k]+=sizeByRep[y]+invByRep[y];
        for(int i=0;i<12;i++)for(int j=0;j<12;j++){
            if(!invByRep[y])ck(z[i][j]==z[j][i],"self-inverse orbit");
            auto save=[&](U n,U count,U witness){
                if(!count)return;
                if(n>cap[k][i][j]||arg[k][i][j]==N){
                    cap[k][i][j]=n;arg[k][i][j]=witness;
                }
                if(n==ball[i]+ball[j]-N) covers[0][i][j]+=count;
                checksum[i][j]+=L(n)*count;
            };
            save(z[i][j],sizeByRep[y],y);
            save(z[j][i],invByRep[y],back);
        }
    }
    for(int k=0;k<12;k++)ck(seen[k]==U(H[1].total[k]),"distance census");
    cout<<"direct "<<tests<<" per_case "<<N<<endl;
    for(int i=0;i<12;i++)for(int j=0;j<12;j++){
        ck(checksum[i][j]==L(ball[i])*ball[j],"pair total");
        if(i>=8&&i<=10&&j>=6&&j<=i)
            cout<<"pair "<<i<<" "<<j<<" "<<covers[0][i][j]<<endl;
    }
    for(int k=11;k>0;k--)for(int i=0;i<12;i++)for(int j=0;j<12;j++){
        if(k<11&&cap[k][i][j]<cap[k+1][i][j]){
            cap[k][i][j]=cap[k+1][i][j];arg[k][i][j]=arg[k+1][i][j];
        }
        ck(t.cost[arg[k][i][j]]>=k,"wrong distance");
    }
    for(int k=1;k<=11;k++){
        for(int i=0;i<12;i++){
            cout<<"cap "<<k<<" "<<i;
            for(int j=0;j<12;j++)cout<<" "<<cap[k][i][j];
            cout<<'\n';
        }
    }
    cerr<<"seconds "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}
}
int main()try{
    setup();profile::prepare();
    for(auto& g:profile::arg)for(auto& r:g)r.fill(pairs::N);
    pairs::Table t(H[1]);profile::orbits(t);profile::compute(t);
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
