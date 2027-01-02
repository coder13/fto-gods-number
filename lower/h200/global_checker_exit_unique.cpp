// Distinct depth-six arrivals per permitted next axis, in a fixed edge frame.
#define EXTRA_TESTS
#include "capacity.cpp"
#include <map>
#include <fstream>
using State=array<unsigned char,60>;
using Ax=array<U,4>;
State block[4][8],colour[12],home;
map<State,int> seen;
vector<Ax> raw(N),kept(N),strict6(N),strict5(N);
int limit=4;
void visit(const State& x,int last,int d){
    Row e;for(int i=0;i<12;i++)e[i]=x[24+i]-24;
    auto q=mul(act[0].labels[e[0]],e);
    int i=owner[rank0(q)]/48;
    if(q==rep[i]){
        State y;for(int j=0;j<60;j++)y[j]=colour[e[0]][x[j]];
        int &mask=seen[y];
        if(d<limit)mask=16;
        else if(d==6)for(int a=0;a<4;a++)if(a!=last){
            raw[i][a]++;

            mask|=1<<a;
        }
        if(d==limit&&last>=0)mask|=32<<last;
    }
    if(d==limit)return;
    for(int a=0;a<4;a++)if(a!=last)for(int m=0;m<(d==limit-1?4:8);m++){
        State y;for(int j=0;j<60;j++)y[j]=x[block[a][m][j]];
        visit(y,a,d+1+(m>=4));
    }
}
#include "global_checker_prefix_seven.hpp"
int lane[48][16][16];
State nativeTurns[16];
#include "global_checker_terminal_loss.hpp"
void init(){
    auto &turns=nativeTurns;
    auto get=[](State& x){for(auto &v:x){int n;cin>>n;assert(cin&&n>=0&&n<60);v=n;}};
    get(home);for(auto &x:turns)get(x);
    for(int i=0;i<12;i++){
        get(colour[i]);for(int j=0;j<12;j++)assert(colour[i][24+j]==24+act[0].labels[i][j]);
    }
    auto edge=[](State x){Row r;for(int j=0;j<12;j++)r[j]=x[j+24]-24;return r;};
    for(int a=0;a<4;a++)for(int m=0;m<8;m++){
        int hits=0;
        auto test=[&](State x){if(edge(x)==layer[a][m]){block[a][m]=x;hits++;}};
        if(m<4){for(auto x:turns)test(x);}
        else for(int j=0;j<2;j++)for(int k=2;k<4;k++){
            State x;for(int b=0;b<60;b++)x[b]=block[a][j][block[a][k][b]];
            test(x);
        }
        assert(hits==1);
    }
    // Both steps are undone by right multiplication. Conjugate the
    // second exit into the frame where the first one is undone.
    int transport[48][16],forward[16];
    for(int i=0;i<16;i++){
        Row r=layer[i/4][i%4];
        forward[i]=-1;
        for(int m=0;m<16;m++)if(edge(turns[m^8])==r)forward[i]=m;
        assert(forward[i]>=0);
        for(int g=0;g<48;g++){
            int &t=transport[g][i];t=-1;
            for(int j=0;j<16;j++)if(mul(act[g].site,r)==mul(layer[j/4][j%4],act[g].site))t=j;
            assert(t>=0&&t/4==act[g].axis[i/4]&&t%4/2==((i%4/2)^act[g].flip));
        }
    }
    int freq[16]={};
    for(int i=0;i<16;i++)for(int j=0;j<16;j++)if(i/4!=j/4){
        int key=256;
        for(auto &t:transport)key=min(key,16*forward[t[i]]+forward[t[j]]);
        assert(key==1||key==3||key==9||key==11);
        freq[key]++;lane[0][i][j]=key/2%2+2*(key/8);
    }
    for(int k:{1,3,9,11})assert(freq[k]==48);
    for(int g=1;g<48;g++)for(int i=0;i<16;i++)for(int j=0;j<16;j++)
        lane[g][i][j]=lane[0][i][transport[g][j]];
    for(limit=5;limit<=6;limit++){
        seen.clear();visit(home,-1,0);
        auto &out=limit==5?strict5:strict6;
        for(auto &[y,mask]:seen)if(!(mask&16)){
            Row e;for(int i=0;i<12;i++)e[i]=y[24+i]-24;
            int j=locate(e)/48;assert(e==rep[j]&&(mask>>5));
            for(int a=0;a<4;a++){
                if(limit==6&&(mask&(1<<a)))kept[j][a]++;
                if(!(mask&(32<<a)))out[j][a]++;
            }
        }
    }
}
using H=array<U,5>;
using Cap=array<U,4>;
int main(int argc,char** argv){
    read_input();string token;while(cin>>token&&token!="MODEL"){}init();
    PairTail::enabled=argc>2;
    readGroups();int depth;cin>>depth;if(depth){
        assert(depth==6);
        buildSix(5);
        auto canonical=[](const auto& rows){
            vector<vector<array<int,14>>> result;
            for(auto &row:rows){
                result.emplace_back();
                for(auto &x:row){
                    array<int,14> key={x.axis,x.d};
                    copy(x.back.begin(),x.back.end(),key.begin()+2);
                    result.back().push_back(key);
                }
                sort(result.back().begin(),result.back().end());
            }
            sort(result.begin(),result.end());return result;
        };
        assert(canonical(six)==canonical(groups));six.clear();
        buildSix(depth);
    }
    if(argc>2)stride8=atoi(argv[2]);
    cin>>seven;assert(cin);
    if(seven){auto restore=raw;expandSeven();raw.swap(restore);}
    vector<array<int,32>> adj(N);
    for(int i=0;i<N;i++)for(int a=0;a<4;a++)for(int m=0;m<8;m++)
        adj[i][8*a+m]=locate(mul(rep[i],layer[a][m]));
    vector<int> row(2*N,-1);
    vector<array<int,81>> rows;
    int diff[2][81][81];
    for(int s=0;s<2;s++){
        map<Row,int> id;
        for(int t=0;t<81;t++)id[tail[s][t].back]=t;
        for(int a=0;a<81;a++)for(int b=0;b<81;b++)
            diff[s][a][id.at(mul(tail[s][a].back,tail[s][b].back))]=b;
    }
    vector<int> side;
    for(int k=0;k<2*N;k++)if(row[k]<0){
        int s=k%2;side.push_back(s);array<int,81> r;
        for(int t=0;t<81;t++){
            int j=locate(mul(rep[k/2],tail[s][t].back));
            r[t]=2*(j/48)+(s^act[j%48].flip);
            if(row[r[t]]<0)row[r[t]]=81*int(rows.size())+t;
        }
        rows.push_back(r);
    }
    for(int filter=0;filter<=2;filter++){
        vector<Ax> one(N),two(N),cur(N);
        vector<H> pre(2*N);pre[0][0]=pre[1][0]=1;one[0].fill(1);
        for(int d=1;d<=14;d++){
            for(int i=0;i<N;i++){
                Ax v={};U sum=0;
                for(int a=0;a<4;a++)for(int m=0;m<8;m++){
                    int j=adj[i][8*a+m];
                    U n=(m<4?one:two)[j/48][act[j%48].axis[a]];
                    v[a]+=n;sum+=n;
                    if(m<4)pre[2*i+1-m/2][max(0,d-10)]+=n;
                }
                for(int a=0;a<4;a++)cur[i][a]=sum-v[a];
                if(filter==2&&d==8&&selected8(i))countEight(i,adj[i],v,cur[i]);
                if(filter==2&&!groups.empty()&&(d>=7&&d<=9)){
                    if(!i)before[d-7].resize(N);
                    before[d-7][i]=(seven&&d==7)?single7[i]:v;
                }
            }
            if(d==6){assert(cur==raw);if(filter)cur=kept;
                if(filter==2){
                    for(int j=0;j<N;j++)for(int a=0;a<4;a++){
                        assert(strict5[j][a]<=one[j][a]&&strict6[j][a]<=kept[j][a]);
                    }
                    cur=strict6;one=strict5;
                }}
            if(seven&&filter==2&&d==7){
                for(int j=0;j<N;j++)for(int a=0;a<4;a++)assert(strict7[j][a]<=cur[j][a]);
                cur=strict7;
            }
            two.swap(one);one.swap(cur);
        }
        vector<Cap> use(2*N);
        for(int k=0;k<2*N;k++){
            int h=row[k]/81,a=row[k]%81;assert(rows[h][a]==k);
            for(int b=0;b<81;b++){
                auto &p=pre[rows[h][b]];auto &w=tail[side[h]][diff[side[h]][a][b]].ball;
                auto &u=use[k];
                u[0]+=(p[0]+p[1]+p[2])*w[0]+p[3]*w[1]+p[4]*w[2];
                u[1]+=(p[0]+p[1])*w[0]+p[2]*w[1]+p[3]*w[2]+p[4]*w[3];
                u[2]+=p[0]*w[0]+p[1]*w[1]+p[2]*w[2];
                u[3]+=p[3]*w[3];
            }
        }
        map<int,array<U,6>> losses;
        if(filter==2&&!groups.empty()){
            map<pair<int,int>,U> cache;
            for(int i:{413724,255571}){
            if((!depth||PairTail::enabled)&&i!=413724)continue;
            auto &eliminated=losses[i];
            auto add=[&](int slot,int ex,int dest){
                auto k=make_pair(ex,dest);
                if(!cache.count(k))cache[k]=loss(rep[dest/2],dest%2,ex);
                U n=cache.at(k);
                assert(n<=use[dest][ex]+(ex==2?use[dest][3]:0));eliminated[slot]+=n;
            };
            for(int a=0;a<4;a++)for(int m=0;m<4;m++){
                int j=adj[i][8*a+m];
                add(1,1,2*(j/48)+((1-m/2)^act[j%48].flip));
                for(int s=0;s<2;s++)for(int b=0;b<4;b++)if(b!=act[j%48].axis[a])
                for(int r=0;r<2;r++){
                    int k=adj[j/48][8*b+2*(1-s)+r];
                    if(depth&&lane[j%48][4*b+2*(1-s)+r][4*a+m]%2)continue;
                    add(2+lane[j%48][4*b+2*(1-s)+r][4*a+m],2,2*(k/48)+(s^act[k%48].flip));
                }
            }
            for(int s=0;s<2;s++){
                add(0,0,2*i+s);
                U n=cache.at({0,2*i+s});
                cout<<"terminal "<<s<<" "<<n<<" "<<use[2*i+s][0]<<endl;
                assert(n<=use[2*i+s][0]);
            }

            if(stride8==1&&i==413724){
                U old[4]={},gross[4]={};int records=0;
                for(int first=0;first<16;first++)for(int last=0;last<16;last++){
                    if(first/4==last/4)continue;
                    auto back=[&](int u){return layer[u/4][u%4];};
                    auto name=[&](int u){
                        for(int m=0;m<16;m++)if(nativeTurns[m^8]==block[u/4][u%4])return m;
                        return -1;
                    };
                    int h=locate(mul(mul(rep[i],back(last)),back(first)));
                    int dest=2*(h/48)+((1-first%4/2)^act[h%48].flip);
                    auto k=make_pair(2,dest);
                    if(!cache.count(k))cache[k]=loss(rep[dest/2],dest%2,2);
                    U n=cache.at(k),cost=use[dest][2]+use[dest][3];
                    int band=lane[0][first][last];
                    assert(cost>=n&&name(first)>=0&&name(last)>=0);
                    old[band]+=n;gross[band]+=cost;records++;
                    cout<<"offer "<<name(first)<<" "<<name(last)<<" "<<band<<" "<<cost<<" "<<n<<endl;
                }
                assert(records==192&&old[0]==eliminated[2]&&old[2]==eliminated[4]);
            }
            cout<<"loss "<<i;for(auto n:eliminated)cout<<" "<<n;cout<<endl;
            }
        }
        if(filter==2&&PairTail::enabled)cout<<"pair tables "<<PairTail::shift.size()<<" "<<PairTail::counts.size()<<endl;
        vector<array<array<array<U,2>,4>,2>> step(N);
        vector<Cap> totals(N);
        for(int i=0;i<N;i++)for(int s=0;s<2;s++){
            totals[i][0]+=use[2*i+s][0];
            for(int a=0;a<4;a++)for(int m=0;m<2;m++){
                int j=adj[i][8*a+2*(1-s)+m];
                auto &u=use[2*(j/48)+(s^act[j%48].flip)];
                totals[i][1]+=u[1];
                for(int b=0;b<4;b++)if(b!=a)for(int l=0;l<2;l++)step[i][s][b][l]+=u[l+2];
            }
        }
        ifstream file(argv[1]);string line;getline(file,line);
        array<int,193> histogram{};
        U margin[2]={~U(0),~U(0)},bestNeed=0;int bottleneck[2]={},critical=0;
        U minimum[16];fill_n(minimum,16,~U(0));int worstId[16]={},fail[16]={};
        Big slots=0;U orbits=0,maxOrbit=0;int orbitEdge=-1;
        U worst=~U(0);int wid=-1;Big gaps[3]={};int cnt[3]={};
        for(int i=0;i<N;i++){
            auto &v=totals[i];
            U exits[2]={};
            for(int a=0;a<4;a++)for(int m=0;m<4;m++){
                int j=adj[i][8*a+m];
                for(int s=0;s<2;s++)for(int l=0;l<2;l++){
                    U amount=step[j/48][s][act[j%48].axis[a]][l];
                    v[l+2]+=amount;
                    exits[(s^act[j%48].flip)==m/2]+=amount;
                }
            }
            getline(file,line);replace(line.begin(),line.end(),',',' ');
            int id,weight;char edge[32];unsigned long long n[8];
            assert(sscanf(line.c_str(),"%d %31s %d %llu %llu %llu %llu %llu %llu %llu %llu",
                &id,edge,&weight,&n[0],&n[1],&n[2],&n[3],&n[4],&n[5],&n[6],&n[7])==11);
            assert(i==id&&mass[i]==weight&&show(rep[i])==edge);
            if(!filter)assert(v[0]==n[0]&&v[1]==n[1]&&exits[0]==n[6]&&exits[1]==n[7]);
            U sum=v[0],D=1573679923200000ULL;
            for(int l=0;l<3;l++)if((sum+=v[l+1])<D){cnt[l]++;gaps[l]+=Big(weight)*(D-sum);}
            if(sum<worst){worst=sum;wid=i;}
            if(filter==2){
                U base=v[0]+v[1];
                for(int t=0;t<2;t++)if(base+exits[t]<margin[t]){
                    margin[t]=base+exits[t];bottleneck[t]=i;
                }
                if(base<D||base<*max_element(minimum+1,minimum+16)){
                    U bands[4]={};int freq[4]={};array<U,192> choices;int z=0;
                    for(int a=0;a<4;a++)for(int m=0;m<4;m++){
                        int j=adj[i][8*a+m];
                        for(int s=0;s<2;s++)for(int b=0;b<4;b++)if(b!=act[j%48].axis[a])
                        for(int r=0;r<2;r++){
                            int k=adj[j/48][8*b+2*(1-s)+r];
                            auto &w=use[2*(k/48)+(s^act[k%48].flip)];
                            int band=lane[j%48][4*b+2*(1-s)+r][4*a+m];
                            freq[band]++;bands[band]+=w[2]+w[3];
                            choices[z++]=w[2]+w[3];
                        }
                    }
                    assert(z==192&&accumulate(choices.begin(),choices.end(),base)==sum);
                    for(int f:freq)assert(f==48);
                    assert(bands[0]+bands[2]==exits[0]&&bands[1]+bands[3]==exits[1]);
                    for(int mask=1;mask<16;mask++){
                        U u=base;
                        for(int t=0;t<4;t++)if(mask>>t&1)u+=bands[t];
                        if(u<minimum[mask]){minimum[mask]=u;worstId[mask]=i;}
                        fail[mask]+=u<D;
                        if(depth&&losses.count(i)&&(mask==1||mask==4)){
                            auto &x=losses.at(i);
                            cout<<"signed margin "<<i<<" "<<mask<<" "<<int64_t(u)-int64_t(x[0]+x[1]+x[2+mask/2]+D)<<endl;
                        }
                        if(depth&&i==413724&&(mask==2||mask==8)){
                            U saved=losses.at(i)[0]+losses.at(i)[1];
                            assert(u>=saved&&u-saved<D);
                            cout<<"shortfall without two-exit deductions "<<mask<<" "<<D-(u-saved)<<endl;
                        }
                    }
                    if(base>=D)continue;
                    sort(choices.rbegin(),choices.rend());
                    int q=0;U supplied=base;
                    while(supplied<D&&q<192)supplied+=choices[q++];
                    assert(supplied>=D);histogram[q]++;slots+=Big(q)*weight;
                    int stabilizer=48/weight;
                    U orbitNeed=(q+stabilizer-1)/stabilizer;
                    orbits+=orbitNeed;
                    if(orbitNeed>maxOrbit){maxOrbit=orbitNeed;orbitEdge=i;}
                    if(q>bestNeed){bestNeed=q;critical=i;}
                    if(i==255571||i==413724||i==273935)
                        cout<<"edge "<<i<<" "<<base<<" "<<exits[0]<<" "<<exits[1]<<" "<<q<<" "<<supplied-choices[q-1]<<" "<<supplied<<endl;
                }
            }
        }
        if(filter==2){
            for(int t=0;t<2;t++)cout<<"type "<<t<<" "<<bottleneck[t]<<" "<<margin[t]<<endl;
            for(int mask=1;mask<16;mask++)cout<<"subset "<<mask<<" "<<minimum[mask]<<" "<<worstId[mask]<<" "<<fail[mask]<<endl;
            cout<<"stabilizer floor "<<orbits<<" maximum "<<maxOrbit<<" at "<<orbitEdge<<endl;
            cout<<"slots "<<dec(slots)<<" maximum "<<bestNeed<<" at "<<critical<<endl;
            for(int q=1;q<=192;q++)if(histogram[q])cout<<"lanes "<<q<<" "<<histogram[q]<<endl;
        }
        cout<<"minimum "<<wid<<" "<<worst<<endl;
        for(int l=0;l<3;l++)cout<<filter<<" "<<l<<" "<<cnt[l]<<" "<<dec(gaps[l])<<endl;
    }
}
