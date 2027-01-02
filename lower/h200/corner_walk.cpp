// Count normal continuations matching the whole corner row and one tagged
// edge or centre. Double precision is for ordering only, never for pruning.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>
using namespace std;
constexpr int N=11520, D=12;
using Vec=array<double,16>;
using Row=array<uint8_t,24>;
using Perm=array<int,60>;
array<Perm,16> moves;
array<Perm,12> recolor, goal;
array<int,36> toSlot;
int part[3][D], canon[44], target[3]={24,36,39};
int nextCorner[N][16], recorner[N][12], goalCorner[12];
bool allow[16][16];
vector<Row> corners(N);
int rankOf(Row r){
    auto it=lower_bound(corners.begin(),corners.end(),r);
    if(it==corners.end() || *it!=r) throw runtime_error("corner lookup");
    return int(it-corners.begin());
}
void init(){
    for(auto& m:moves) for(auto& x:m) cin>>x;
    for(auto& c:recolor) for(auto& x:c) cin>>x;
    for(auto& g:goal) for(auto& x:g) cin>>x;
    for(auto& a:allow) for(auto&& x:a) cin>>x;
    for(auto& r:corners) for(auto& x:r) {int i; cin>>i; x=i;}
    for(auto& a:part) for(int j=0;j<D;j++) {cin>>a[j];toSlot[a[j]-24]=j;}
    if(!cin) throw runtime_error("model input");
    for(int k=0;k<3;k++) for(int j:part[k]) {
        int a=goal[0][j],r=0;
        while(r<12 && recolor[r][a]!=target[k]) ++r;
        if(r==12) throw runtime_error("missing recoloring");
        canon[a]=r;
    }
    Row row;
    for(int r=0;r<12;r++) {
        copy_n(goal[r].begin(),24,row.begin());
        goalCorner[r]=rankOf(row);
    }
    for(int i=0;i<N;i++) {
        for(int m=0;m<16;m++) {
            for(int j=0;j<24;j++) row[j]=corners[i][moves[m][j]];
            nextCorner[i][m]=rankOf(row);
        }
        for(int r=0;r<12;r++) {
            for(int j=0;j<24;j++) row[j]=recolor[r][corners[i][j]];
            recorner[i][r]=rankOf(row);
        }
    }
}
vector<Vec> table(int k,int depth){
    vector<Vec> a(N*D),b(N*D);
    for(int r=0;r<12;r++) for(int j=0;j<D;j++)
        if(goal[r][part[k][j]]==target[k]) a[goalCorner[r]*D+j].fill(1);
    int pull[D][16];
    for(int j=0;j<D;j++) for(int m=0;m<16;m++)
        pull[j][m]=toSlot[moves[m^8][part[k][j]]-24];
    for(int d=0;d<depth;d++) {
        for(int i=0;i<N;i++) for(int j=0;j<D;j++) {
            Vec v;
            double total=0;
            for(int m=0;m<16;m++){
                v[m]=a[nextCorner[i][m]*D+pull[j][m]][m];
                total+=v[m];
            }
            auto& dst=b[i*D+j];
            for(int m=0;m<8;m++) {
                double x=total-v[m]-v[m+8];
                for(int q=0;q<m;q++) if(!allow[m][q]) x-=v[q]+v[q+8];
                dst[m]=dst[m+8]=x;
            }
        }
        a.swap(b);
    }
    return a;
}
int main(){
    init();
    int d;
    if(!(cin>>d)||d<1||d>23) return 1;
    vector<Vec> t[3];
    for(int k=0;k<3;k++) t[k]=table(k,d);
    cout.precision(16);
    int m,n;
    while(cin>>m>>n){
        int body[36];
        for(int& v:body) cin>>v;
        // The twelve mutually exclusive locations of one edge give
        // the unconditional count of corner matches.
        double all=0,edge=0,center=0;
        for(int a=0;a<n;a++){
            int i;cin>>i;
            if(!cin||i<0||i>=N||m<0||m>=16) throw runtime_error("bad row");
            double c=0,x=0,y=0;
            for(int j=0;j<D;j++) c+=t[0][i*D+j][m];
            for(int k=0;k<3;k++) for(int j=0;j<D;j++){
                int label=body[part[k][j]-24];
                double u=t[k][recorner[i][canon[label]]*D+j][m];
                (k==0?x:y)+=u;
            }
            all+=c;edge+=x;center+=y;
        }
        cout<<all<<' '<<edge<<' '<<center<<'\n';
    }
    return 0;
}
