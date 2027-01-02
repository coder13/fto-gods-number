// Select inverse-paired checkpoints for 11+12, 12+11 and labelled 12+12.
#define FTO_PIVOT_LIBRARY
#include "global_pivot.cpp"
#include <queue>
using FaceRow=array<int,16>;
using Triple=array<int,3>;
static FaceRow nextId[NE],oppositeId[NE];
static int keyId(int i){return min(i,invId[i]);}
static L cost[NE],mass[NE];
static bool chosen[NE];

static void graph(){
    for(int m=0;m<8;m++)for(int p=0;p<60;p++){
        check(moves[m][moves[m][p]]==moves[m+8][p],"square");
        check(moves[m+8][moves[m][p]]==p,"undo");
    }
    for(int i:byRank)mass[i]+=12;
    for(int i=0;i<int(NE);i++){
        int k=0;
        for(int m=0;m<16;m++){
            auto u=stepEdge(edges[i],m);
            nextId[i][m]=id(u);
            for(int n=0;n<16;n++)if(m%8<n%8&&commutes[m][n]){
                check(k<16,"excess pairs");
                oppositeId[i][k++]=id(stepEdge(u,n));
            }
        }
        check(k==16,"opposites");
    }
}
// Count canonical paths per fixed edge, retaining multiplicities.
// The normal form groups opposite faces into blocks of size one or two.
static vector<vector<int64_t>> c(13,vector<int64_t>(NE));
static void prices(){
    Edge solvedEdge;copy_n(solved.begin()+24,12,solvedEdge.begin());
    int root=id(solvedEdge);
    check(mass[root]==12,"goal frames");
    for(auto& f:frames){
        Edge e;copy_n(f.begin()+24,12,e.begin());check(id(e)==root,"goal edge");
    }
    const int rhs[]={1,2,-3,-4,4};
    L normal[13]={1,16,208};
    for(int d=0;d<=12;d++){
        if(d>=3)normal[d]=12*(normal[d-1]+normal[d-2]);
        L total=0;
        for(int i=0;i<int(NE);i++){
            int64_t v=(i==root&&d<5)?rhs[d]:0;
            if(d>=1)v-=2*c[d-1][i];
            if(d>=2)v-=13*c[d-2][i];
            if(d>=3)v-=12*c[d-3][i];
            if(d>=4)v+=12*c[d-4][i];
            if(d>=1)for(int j:nextId[i])v+=c[d-1][j];
            if(d>=2){
                for(int j:nextId[i])v+=c[d-2][j];
                for(int j:oppositeId[i])v-=c[d-2][j];
            }
            check(v>=0,"negative paths");
            c[d][i]=v;cost[i]+=v;
            total+=v*mass[i];
        }
        check(total==12*normal[d],"normal path mass");
        for(int i=0;i<int(NE);i++)check(c[d][i]==c[d][invId[i]],"inverse cost");
        cout<<"paths "<<d<<" "<<normal[d]<<' '<<total<<'\n';
    }
}

struct Pick{
    int i,gain;L price;
    bool operator<(const Pick& p)const{
        L a=gain*p.price,b=p.gain*price;
        return a==b?i>p.i:a<b;
    }
};
static void selectTriangles(bool weighted){
    fill(begin(chosen),end(chosen),false);
    vector<Triple> faces;
    for(int i=0;i<int(NE);i++)for(int m=0;m<8;m++){
        Triple t={keyId(i),keyId(nextId[i][m]),keyId(nextId[i][m+8])};
        sort(t.begin(),t.end());
        faces.push_back(t);
    }
    sort(faces.begin(),faces.end());
    faces.erase(unique(faces.begin(),faces.end()),faces.end());
    vector<vector<int>> at(NE);
    for(int k=0;k<int(faces.size());k++){
        const auto& t=faces[k];
        for(int j=0;j<3;j++)if(!j||t[j]!=t[j-1])at[t[j]].push_back(k);
    }
    vector<int> gain(NE),hits(faces.size()),order;
    priority_queue<Pick> q;
    L baseline=0;int pairs=0;
    for(int i=0;i<int(NE);i++)if(keyId(i)==i){
        check(!at[i].empty()&&cost[i],"unused pair");
        gain[i]=at[i].size();
        q.push({i,gain[i],weighted?cost[i]:1});
        baseline+=cost[i];pairs++;
    }
    while(!q.empty()){
        auto p=q.top();q.pop();
        int i=p.i;
        if(!gain[i])continue;
        if(gain[i]!=p.gain){q.push({i,gain[i],p.price});continue;}
        order.push_back(i);
        chosen[i]=chosen[invId[i]]=true;
        for(int k:at[i])if(++hits[k]==1){
            auto& t=faces[k];
            for(int j=0;j<3;j++)if(!j||t[j]!=t[j-1])gain[t[j]]--;
        }
    }
    for(auto it=order.rbegin();it!=order.rend();++it){
        int i=*it;
        if(any_of(at[i].begin(),at[i].end(),[&](int k){return hits[k]==1;}))continue;
        for(int k:at[i])hits[k]--;
        chosen[i]=chosen[invId[i]]=false;
    }
    check(*min_element(hits.begin(),hits.end())>=1,"missing constraint");
    L seeds=0,raw=0,needed[4]={};int jobs=0,classes=0;
    ofstream out(weighted?"priced.txt":"plain.txt");
    for(int i=0;i<int(NE);i++){
        if(chosen[i]){
            classes++;raw+=mass[i];
            if(keyId(i)==i){
                jobs++;seeds+=cost[i];
                for(B x:edges[i])out<<'0'<<"0123456789ab"[x-24];
                out<<'\n';
            }
        }
        for(int m=0;m<8;m++){
            int n=chosen[i]+chosen[nextId[i][m]]+chosen[nextId[i][m+8]];
            check(n>0,"missing triangle");needed[n]+=mass[i];
        }
    }
    out.close();check(bool(out),"write checkpoints");
    cout<<(weighted?"priced":"plain")<<" constraints "<<faces.size()<<" pairs "<<jobs<<"/"<<pairs
        <<" classes "<<classes<<" raw "<<raw<<" seeds "<<seeds<<"/"<<baseline
        <<" incidence "<<needed[1]<<' '<<needed[2]<<' '<<needed[3]<<endl;
}

// Replay the original solutions. Check the actual replacement on all 60
// sites and record which cuts succeeded, before and after symmetry.
static L tally[24][6];
static Row after(const Row& x,int m){
    Row y;
    for(int k=0;k<60;k++)y[k]=x[moves[m][k]];
    return y;
}
static bool hit(const Row& x){
    Edge e;copy_n(x.begin()+24,12,e.begin());return chosen[id(e)];
}
static B assessTriangle(const Body& b,int i,const string& s){
    int n=s=="-"?0:s.size();
    check(n<=23,"bad length");
    Row x[24];int m[23];
    copy(b.begin(),b.end(),x[0].begin()+24);
    copy(corners[i].begin(),corners[i].end(),x[0].begin());
    for(int j=0;j<n;j++){
        char c=s[j];
        check((c>='0'&&c<='9')||(c>='a'&&c<='f'),"bad turn");
        m[j]=c>='a'?10+c-'a':c-'0';
        x[j+1]=after(x[j],m[j]);
    }
    check(find(begin(frames),end(frames),x[n])!=end(frames),"bad solution");
    bool direct=false,flex=false,swap=false;
    for(int j=max(0,n-12);j<=min(12,n);j++){
        bool ok=hit(x[j]);
        direct|=j<=11&&ok;
        flex|=ok;
        if(j>0&&j<n&&commutes[m[j-1]][m[j]])
            swap|=hit(after(x[j-1],m[j]));
    }
    B bits=1|(direct?2:0)|(flex?4:0)|((flex||swap)?8:0);
    // Make a constructive ordinary 11+12 split whenever n<=22.
    if(n<=21&&!direct){
        int j=min(n,10);
        for(int a:{0,8})if(hit(after(x[j],a))){
            check(after(after(x[j],a),a^8)==x[j]&&j+1<=11&&1+n-j<=12,"detour");
            direct=true;break;
        }
        check(direct,"radius one");
    }
    if(n==22&&!direct){
        auto middle=after(x[10],m[10]^8);
        check(hit(middle)&&after(middle,m[10]^8)==x[11],"split at 22");
        direct=true;
    }
    if(direct||flex)bits|=16;
    if(direct||flex||swap)bits|=32;
    if(n==23&&!flex){
        auto middle=after(x[11],m[11]^8);
        check(hit(middle)&&after(middle,m[11]^8)==x[12],"labelled join");
    }else check(bits&16,"no split");
    for(int j=0;j<6;j++)tally[n][j]+=bool(bits&(1<<j));
    return bits;
}
static void replay(){
    ifstream file("complete.txt");
    string tag,t,s;
    Count a[6];set<Body> seen;
    for(int j=0;j<1448;j++){
        check(bool(file>>tag>>t)&&tag=="FTO1","bad header");
        auto b=readhex<36>(t);
        auto [key,g]=canon(b);
        check(seen.insert(key).second,"duplicate body");
        Mask flags{};
        for(int i=0;i<N;i++){
            check(bool(file>>s),"missing solution");
            flags[act[g][i]]=assessTriangle(b,i,s);
        }
        auto h=stabilizer(key);
        closeMask(flags,h);
        for(int k=0;k<6;k++)a[k].add(flags,h,1<<k);
    }
    check(!(file>>tag),"trailing ledger");
    const string labels[]={"all","direct","either","swaps","ordinary","ordinary_swaps"};
    for(int k=0;k<6;k++)a[k].print(labels[k]);
    for(int d=0;d<24;d++)if(tally[d][0]){
        cout<<"length "<<d;
        for(auto n:tally[d])cout<<" "<<n;
        cout<<"\n";
    }
}
// Independently enumerate the normal depth-5 paths from one solved
// frame. Build the solution backwards so its leading pair is available.
static L small[NE][3];
static void control(const Edge& x,int d,int first=-1,int second=-1){
    if(d==5){
        int i=id(x);
        if(!chosen[i])return;
        int n=!chosen[id(stepEdge(x,first))];
        if(commutes[first][second])n+=!chosen[id(stepEdge(x,second))];
        small[i][0]++;small[i][1]+=n>0;small[i][2]+=n;
        return;
    }
    for(int m=0;m<16;m++){
        if(first>=0&&(m%8==first%8||(m%8>first%8&&commutes[m][first])))continue;
        control(stepEdge(x,m^8),d+1,m,first);
    }
}
// Count retained depth-12 paths with either possible leading label. An
// opposite pair can be emitted in both orders. Count its path just once.
// T is invariant under replanning the face order, but the test on its
// first move is not. Keep the axis fixed while traversing its 3x3 grid.
static void filterCosts(){
    Edge root;copy_n(solved.begin()+24,12,root.begin());control(root,0);
    vector<L> retained(NE),labels(NE);
    L shortAll=0,shortSelected=0,direct=0,withLabels=0,selected12=0;
    for(int i=0;i<int(NE);i++){
        if(i==keyId(i))shortAll+=cost[i]-c[12][i];
        if(!chosen[i])continue;
        if(i==keyId(i))shortSelected+=cost[i]-c[12][i];
        L total=0,smallCounts[3]={};
        for(int a=0;a<8;a++)for(int b=a+1;b<8;b++)if(commutes[a][b]){
            int grid[3][3];
            for(int j=0;j<3;j++)for(int k=0;k<3;k++){
                Edge e=edges[i];
                if(j)e=stepEdge(e,a+8*(j-1));
                if(k)e=stepEdge(e,b+8*(k-1));
                grid[j][k]=id(e);
            }
            for(int j=0;j<3;j++)for(int k=0;k<3;k++)if(j||k){
                int n=12-(j!=0)-(k!=0);
                // Ways to finish at this vertex with no initial block on this axis.
                // D^2 B = ((1+t)I-tX)((1+t)I-tY) T, D=1+t-2t^2.
                int64_t r[12]={};
                int v=grid[j][k];
                for(int d=0;d<=n;d++){
                    int64_t t=c[d][v];
                    if(d>=1)t+=2*c[d-1][v]-2*r[d-1];
                    if(d>=2)t+=c[d-2][v]+3*r[d-2];
                    if(d>=3)t+=4*r[d-3];
                    if(d>=4)t-=4*r[d-4];
                    for(int l=1;l<=2;l++){
                        int x=grid[(j+l)%3][k],y=grid[j][(k+l)%3];
                        if(d>=1)t-=c[d-1][x]+c[d-1][y];
                        if(d>=2){
                            t-=c[d-2][x]+c[d-2][y];
                            for(int h=1;h<=2;h++)t+=c[d-2][grid[(j+l)%3][(k+h)%3]];
                        }
                    }
                    check(t>=0,"negative block");r[d]=t;
                }
                int eligible=(j&&!chosen[grid[j][0]])+(k&&!chosen[grid[0][k]]);
                L extra=r[n-7];
                smallCounts[0]+=extra;smallCounts[1]+=eligible?extra:0;smallCounts[2]+=eligible*extra;
                total+=r[n];
                if(eligible)retained[i]+=r[n];
                labels[i]+=eligible*r[n];
            }
        }
        check(total==L(c[12][i]),"leading block total");
        for(int j=0;j<3;j++)check(smallCounts[j]*mass[i]==12*small[i][j],"depth-5 control");
        direct+=retained[i];withLabels+=labels[i];selected12+=total;
    }
    // For paired scans either orientation could need the path. These are
    // bounds on the union, not an independence assumption.
    L low=0,high=0;
    for(int i=0;i<int(NE);i++)if(chosen[i]&&i==keyId(i)){
        int j=invId[i];
        low+=max(retained[i],retained[j]);
        high+=i==j?retained[i]:min(L(c[12][i]),retained[i]+retained[j]);
    }
    cout<<"short_pairs "<<shortSelected<<"/"<<shortAll<<" oriented_12 "<<direct<<"/"
        <<selected12<<" leading_labels "<<withLabels<<" pairs_12_range "<<low<<" "<<high<<endl;
}
int main(int argc,char** argv){
    check(argc==2||(argc==3&&string(argv[2])=="plan"),"edge list [plan]");
    model();setup(argv[1],0,false);
    graph();prices();selectTriangles(false);selectTriangles(true);
    filterCosts();
    if(argc==2)replay();
}
