// All fixed-edge deficits in one pass. Project trit cosets once and
// transpose the same linear map to price normalized prefix support.
#include <fstream>
#include <map>
struct TrieRow {int side;array<int,81> at;};
using PrefixMass=array<array<U,3>,2>;
void support(const char *path,const vector<PrefixMass>& pre,const vector<array<U,4>>& one,const vector<array<int,32>>& adj){
    int diff[2][81][81];
    for(int s=0;s<2;s++){
        map<Row,int> id;
        for(int t=0;t<81;t++)id[tail[s][t].back]=t;
        assert(id.size()==81);
        for(int a=0;a<81;a++)for(int b=0;b<81;b++)
            diff[s][a][id.at(mul(tail[s][a].back,tail[s][b].back))]=b;
    }
    vector<TrieRow> rows;
    vector<int> ownerRow(2*N,-1);
    vector<U> top(2*N),low(2*N),high(2*N),charge(2*N),rev(2*N);
    for(int k=0;k<2*N;k++){
        int s=k%2;
        for(int a=0;a<4;a++)for(int b=0;b<2;b++){
            int j=locate(mul(rep[k/2],layer[a][2*(1-s)+b]));
            top[k]+=one[j/48][act[j%48].axis[a]];
        }
        if(ownerRow[k]>=0)continue;
        TrieRow r;r.side=s;
        for(int t=0;t<81;t++){
            int j=locate(mul(rep[k/2],tail[s][t].back));
            int dest=2*(j/48)+(s^act[j%48].flip);
            r.at[t]=dest;
            if(ownerRow[dest]<0)ownerRow[dest]=81*int(rows.size())+t;
        }
        rows.push_back(r);
        assert(ownerRow[k]>=0);
    }
    for(int k=0;k<2*N;k++){
        auto &r=rows[ownerRow[k]/81];int a=ownerRow[k]%81;
        assert(r.at[a]==k);
        for(int b=0;b<81;b++){
            int j=r.at[b];auto &ball=tail[r.side][diff[r.side][a][b]].ball;
            auto &x=pre[j/2][j%2];
            low[k]+=x[0]*ball[0]+x[1]*ball[1]+x[2]*ball[2];
            high[k]+=top[j]*ball[3];
        }
    }
    ifstream file(path);string line;getline(file,line);
    Big need=0,credited=0,supply=0;int active=0,tested=0;
    constexpr U D=1573679923200000ULL;
    struct Residual {U gap,supply;int edge;array<int,192> slots;};
    vector<Residual> cases;
    for(int i=0;i<N;i++){
        getline(file,line);assert(file);
        replace(line.begin(),line.end(),',',' ');
        int index,weight;char edge[32];unsigned long long n[8];
        assert(sscanf(line.c_str(),"%d %31s %d %llu %llu %llu %llu %llu %llu %llu %llu",
            &index,edge,&weight,&n[0],&n[1],&n[2],&n[3],&n[4],&n[5],&n[6],&n[7])==11);
        assert(index==i&&weight==mass[i]&&show(rep[i])==edge);
        if(n[0]+n[1]>=D)continue;
        tested++;
        array<int,192> slots;int nr=0;U small=0,large=0;
        for(int s=0;s<2;s++)for(int a=0;a<4;a++)for(int b=0;b<4;b++)if(a!=b)
        for(int m=0;m<2;m++)for(int j=0;j<4;j++){
            int h=locate(mul(mul(rep[i],layer[b][j]),layer[a][2*(1-s)+m]));
            int k=2*(h/48)+(s^act[h%48].flip);
            small+=low[k];large+=high[k];slots[nr++]=k;
        }
        assert(nr==192&&small+large==n[6]+n[7]);
        U gap=D-n[0]-n[1];credited+=Big(weight)*gap;
        if(small>=gap)continue;
        active++;cases.push_back({gap-small,large,i,slots});
    }
    assert(tested==54583);
    sort(cases.begin(),cases.end(),[](auto &a,auto &b){
        return a.gap!=b.gap?a.gap>b.gap:a.edge<b.edge;
    });
    for(auto &x:cases)cout<<"case "<<x.edge<<" "<<mass[x.edge]<<" "<<x.gap<<" "<<x.supply<<"\n";
    map<int,U> control={{413724,13569},{255571,43710},{273935,30086},{272801,17504},
        {273561,9767},{274517,4146},{272790,1793},{267982,100000},{305013,33420},
        {255621,47804},{303845,31268},{413999,1164},{260783,51786}};
    auto measure=[&](int take,int power){
    need=supply=0;
    fill(charge.begin(),charge.end(),0);
    fill(rev.begin(),rev.end(),0);
    for(int j=0;j<take;j++){
        auto &x=cases[j];
        U weight=power<0?control.at(x.edge):mass[x.edge];
        for(int b=0;b<power;b++)weight*=1+x.gap/10000000000000ULL;
        need+=Big(weight)*x.gap;supply+=Big(weight)*x.supply;
        for(int k:x.slots)charge[k]+=weight;
    }
    cout<<"take "<<take<<" power "<<power<<endl;
    for(int k=0;k<2*N;k++)if(charge[k]){
        auto &r=rows[ownerRow[k]/81];int a=ownerRow[k]%81;
        for(int b=0;b<81;b++)rev[r.at[b]]+=charge[k]*tail[r.side][diff[r.side][a][b]].ball[3];
    }
    vector<Big> start(N),entry(N);
    vector<pair<U,int>> ranked;
    for(int i=0;i<N;i++){
        for(int s=0;s<2;s++){
            U price=rev[2*i+s];if(!price)continue;
            entry[i]+=Big(price)*top[2*i+s];
            for(int a=0;a<4;a++)for(int b=0;b<2;b++){
                int j=adj[i][8*a+2*(1-s)+b];
                start[j/4]+=Big(price)*one[j/4][j%4];
            }
        }
        ranked.emplace_back((rev[2*i]+rev[2*i+1])*(48/mass[i]),i);
    }
    cout<<"trit_rows "<<rows.size()<<" tested "<<tested<<" active "<<active<<" deficit "<<dec(credited)
        <<" residual "<<dec(need)<<" supply "<<dec(supply)<<endl;
    auto floor=[&](vector<Big> v){
        assert(accumulate(v.begin(),v.end(),Big(0))==supply);
        sort(v.rbegin(),v.rend());Big sum=0;int n=0;
        while(sum<need){sum+=v.at(n++);}
        cout<<n<<" before "<<dec(sum-v[n-1])<<" through "<<dec(sum)<<endl;
    };
    cout<<"pre_lane ";floor(start);cout<<"entry ";floor(entry);
    sort(ranked.rbegin(),ranked.rend());
    Big sum=0,n=0;
    for(auto [price,i]:ranked){
        if(sum>=need)break;
        assert(price);
        Big take=(min(need-sum,entry[i])+price-1)/price;
        sum+=take*price;n+=take;
    }
    assert(sum>=need);
    cout<<"entry_orbits "<<dec(n)<<endl;
    };
    measure(13,-1);
    for(int take:{5,10,20,40,60,70,80,90,100,120,active})measure(take,0);
    for(int p:{1,2})measure(active,p);
}
