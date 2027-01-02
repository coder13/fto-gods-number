// Necessary volume for arbitrary intermediate centre patterns. Lists
// of normal paths are counted algebraically, never enumerated. Include
// every endpoint regardless of edge, corner and name collisions.
#define FRONTIER_ADAPTIVE_LIBRARY
#include "global_frontier_adaptive.cpp"
using I=__int128_t;
string dec(I x){
    check(x>=0,"negative output");
    return x<10?string(1,'0'+int(x)):dec(x/10)+char('0'+x%10);
}
constexpr L perPair=48ULL*239500800*11520;
struct Gates : Census {
    using Row=vector<L>;
    vector<array<U,32>> graph;
    vector<Row> hard,source;
    L total[17]={},upto[17]={};
    void build(bool keepOwners=false){
        groups();orbits(query(solved).second);
        vector<pair<int,int>> pairs;
        for(int m=0;m<16;m++)for(int n=0;n<16;n++)if(m%8<n%8){
            bool commute=true;
            for(int j=0;j<60;j++)commute&=moves[m][moves[n][j]]==moves[n][moves[m][j]];
            if(commute)pairs.emplace_back(m,n);
        }
        check(pairs.size()==16,"opposite pairs");
        graph.resize(rep.size());
        for(U i=0;i<rep.size();i++){
            U j=0;
            for(int m=0;m<16;m++)graph[i][j++]=owner[sh[m][0]->apply(rep[i])]>>6;
            for(auto [m,n]:pairs)graph[i][j++]=owner[sh[n][0]->apply(sh[m][0]->apply(rep[i]))]>>6;
        }
        if(!keepOwners)vector<U>().swap(owner);
        total[0]=upto[0]=1;total[1]=16;upto[1]=17;
        for(int d=2;d<=16;d++){
            total[d]=12*(total[d-1]+total[d-2])+(d==2?4:0);
            upto[d]=upto[d-1]+total[d];
        }
        cerr<<"graph "<<seconds()<<endl;
    }
    void layers(bool rare, U target=nil){
        check(target==nil||(rare&&target<rep.size()),"target index");
        size_t n=rep.size();Row u(n),v(n),w(n),z(n),next(n),sum(n);
        int rhs[5]={1,2,-3,-4,4};
        for(int d=0;d<=(rare?12:16);d++){
            I all=0;
            for(U i=0;i<n;i++){
                bool seed=target==nil?(rare?dist[i]==10:i==0):i==target;
                // Unsigned arithmetic modulo 2^64 is exact: every output
                // counts a subset of at most W(16) paths from one start.
                L a=seed&&d<=4?L(rhs[d]):0;
                if(d){
                    a+=12*z[i]-12*w[i]-13*v[i]-2*u[i];
                    for(U j=0;j<16;j++){
                        auto t=graph[i][j];
                        a+=u[t]+v[t]-v[graph[i][j+16]];
                    }
                }
                check(a<=total[d],"normal path count");
                next[i]=a;sum[i]+=a;all+=I(a)*weight[i];
                if(!rare)check((sum[i]>0)==(dist[i]<=d),"distance agreement");
            }
            check(all==(target==nil?(rare?4:1):weight[target])*I(total[d]),"weighted sum");
            if(rare)hard.push_back(sum);
            else if(d>=11)source.push_back(sum);
            z.swap(w);w.swap(v);v.swap(u);u.swap(next);
            cerr<<(rare?"rare ":"home ")<<d<<" "<<dec(all)<<" "<<sum[0]<<" "<<seconds()<<endl;
        }
    }
    struct Offer{I global,rare;U i;};
    void price(int lo,int hi){
        vector<Offer> v;v.reserve(rep.size());I volume=0,scarce=0;
        for(U i=0;i<rep.size();i++){
            I a=0,b=0;L prev=0;
            for(int d=lo;d<=hi;d++){
                L h=source[d-11][i];I ways=I(h-prev)*weight[i];prev=h;
                a+=ways*upto[23-d];b+=ways*hard[23-d][i];
            }
            volume+=a;scarce+=b;
            v.push_back({a,b,i});
        }
        I checkSum=0;
        for(int d=lo;d<=hi;d++)checkSum+=I(d==lo?upto[d]:total[d])*upto[23-d];
        check(volume==checkSum,"global volume");
        auto home=v[0];
        I need=I(perPair)*range,rareNeed=4*I(perPair);
        // The most favourable volume and rare-target selections can
        // be different. Each cardinality is a separate necessary bound.
        auto take=[&](bool rare){
            auto value=[&](const Offer& x){return rare?x.rare:x.global;};
            sort(v.begin(),v.end(),[&](const Offer& x,const Offer& y){
                return value(x)==value(y)?x.i<y.i:value(x)>value(y);
            });
            I a=0,b=0;U used=0;
            for(auto& x:v){
                if(rare?b>=rareNeed:a>=need)break;
                a+=x.global;b+=x.rare;used++;
            }
            check(a>=need||rare,"insufficient total volume");
            check(b>=rareNeed||!rare,"insufficient rare volume");
            cout<<" "<<used<<" "<<dec(a)<<" "<<dec(b);
        };
        cout<<lo<<" "<<hi<<" "<<dec(volume)<<" "<<dec(scarce)<<" "
            <<dec(home.global)<<" "<<dec(home.rare);
        take(false);take(true);
        cout<<endl;
    }
    // Diffuse the selected prefix counts using all normal continuations
    // at once. This tests every destination pair, not a sample of them.
    void test(const Row& seed,int depth,U count,I expected,I rareExpected){
        size_t n=rep.size();Row u(n),v(n),w(n),z(n),next(n),sum(n);
        int rhs[5]={1,2,-3,-4,4};
        for(int d=0;d<=depth;d++){
            for(U i=0;i<n;i++){
                I a=d<=4?I(seed[i])*rhs[d]:0;
                if(d){
                    a+=12*I(z[i])-12*I(w[i])-13*I(v[i])-2*I(u[i]);
                    for(U j=0;j<16;j++){
                        U t=graph[i][j];
                        a+=I(u[t])+v[t]-v[graph[i][j+16]];
                    }
                }
                check(a>=0&&a+sum[i]<I(1)<<64,"diffusion overflow");
                next[i]=L(a);sum[i]+=L(a);
            }
            z.swap(w);w.swap(v);v.swap(u);u.swap(next);
        }
        I all=0,rare=0,shortage=0;
        L blocked=0;U low=0;
        for(U i=0;i<n;i++){
            I mass=I(sum[i])*weight[i];
            all+=mass;if(dist[i]==10)rare+=mass;
            if(sum[i]<perPair){
                shortage+=I(perPair-sum[i])*weight[i];
                blocked+=weight[i];
            }
            if(sum[i]<sum[low])low=i;
        }
        check(all==expected&&(count==0||rare==rareExpected),"reverse count mismatch");
        cout<<count<<" "<<dec(all)<<" "<<dec(rare)<<" "<<rep[low]<<" "
            <<int(dist[low])<<" "<<sum[low]<<" "<<blocked<<" "<<dec(shortage)<<endl;
        cerr<<"tested "<<count<<" "<<seconds()<<endl;
    }
    void probe(){
        build();layers(true);layers(false);
        vector<Offer> v;
        for(U i=0;i<rep.size();i++){
            I a=I(source[0][i])*weight[i];
            v.push_back({a*upto[12],a*hard[12][i],i});
        }
        // Equal weight per unit of required volume on all starts and on
        // the four most distant centre projections. Ties use BFS order.
        sort(v.begin(),v.end(),[](Offer x,Offer y){
            I a=x.global+(range/4)*x.rare,b=y.global+(range/4)*y.rare;
            return a==b?x.i<y.i:a>b;
        });
        ofstream f("middle.tsv");check(bool(f),"selected file");
        Row seed(rep.size());I a=0,b=0;
        for(U j=0;j<256;j++){
            auto o=v[j];U i=o.i;
            seed[i]=source.front()[i];a+=o.global;b+=o.rare;
            f<<rep[i]<<" "<<int(weight[i])<<" "<<seed[i]<<" "<<hard[12][i]<<"\n";
            if(j+1==64||j+1==256)test(seed,12,j+1,a,b);
        }
        fill(seed.begin(),seed.end(),0);seed[0]=1;
        I tot=1,prev=0,current=1;
        for(int d=1;d<=23;d++){
            I newCount=12*(current+prev)+(d==1||d==2?4:0);
            tot+=newCount;prev=current;current=newCount;
        }
        test(seed,23,0,tot,0);
    }
    void recount(){
        build(true);
        Row seed(rep.size());
        ifstream f("middle.tsv"),g("distinct.tsv");
        I a=0,b=0;
        for(U j=1;j<=256;j++){
            U x,m,s,h,y,r;
            check(bool(f>>x>>m>>s>>h)&&bool(g>>y>>r)&&x==y&&x<range&&r>0&&r<=s,
                  "deduplicated middle record");
            U i=owner.at(x)>>6;
            check(rep[i]==x&&weight[i]==m&&!seed[i],"middle identity");
            seed[i]=r;a+=I(r)*m*upto[12];b+=I(r)*m*h;
            if(j==64||j==256)test(seed,12,j,a,b);
        }
    }
    void runG(){
        build();layers(true);layers(false);
        for(int d=11;d<=16;d++)price(d,d);
        price(13,15);price(11,16);
    }
};
#ifndef FRONTIER_GATES_LIBRARY
int main(int argc,char** argv)try{
    init();Gates gates;
    if(argc==1)gates.runG();
    else if(argc==2&&string(argv[1])=="--distinct")gates.recount();
    else{check(argc==2&&string(argv[1])=="--probe","expected --probe or --distinct");gates.probe();}
}
catch(const exception& e){cerr<<e.what()<<endl;return 1;}
#endif
