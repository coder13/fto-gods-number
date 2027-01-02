// Global ceilings for fixed collections of edge meetings. The two halves
// may normalize independently, leaving the intermediate edge class intact.
#define FAMILY_WAVE_MANY_LIBRARY
#include "family_wave_many.cpp"
namespace capacity {
using namespace many;
using Wide=__int128_t;
using Vec=vector<Wide>;
constexpr Wide perEdge=Wide(369600)*369600*11520;
constexpr Wide total=perEdge*19958400;
string decimal(Wide n){
    check(n>=0,"negative count");
    if(n<10)return string(1,char('0'+n));
    return decimal(n/10)+char('0'+n%10);
}
vector<array<U,16>> turns(N),pairsTo(N);
void prepareGraph(){
    for(U f=0;f<N;f++)for(auto j:incoming[f])
        turns[j.from][j.m]=(f<<10)|j.g;
    for(U i=0;i<N;i++){
        U k=0;
        for(U a=0;a<8;a++)if(a<opposite[a])
            for(U m:{a,a+8})for(U b:{U(opposite[a]),U(opposite[a])+8}){
                U v=turns[i][m],w=turns[i][b];
                U f=turns[v>>10][renameMove[v&1023][b]]>>10;
                check(f==(turns[w>>10][renameMove[w&1023][m]]>>10),"opposite pair");
                pairsTo[i][k++]=f;
            }
        check(k==16,"pair count");
    }
    for(auto& row:turns)for(U& t:row)t>>=10;
}
Wide sum(const Vec& x){return accumulate(x.begin(),x.end(),Wide(0));}
Vec unit(U f){Vec x(N);x[f]=1;return x;}
// F(t) * ((1+2t+13t²+12t³-12t⁴)I - t(1+t)A + t²C) = (1+t-2t²)² I
Vec ballMass(const Vec& x,U radius,Vec* last=nullptr){
    Vec a=x,b(N),c(N),d(N),all=x;
    Wide m=sum(x),m1=m,m2=0;
    for(U n=1;n<=radius;n++){
        Vec v(N);
        int coeff=n==1?2:n==2?-3:n==3?-4:n==4?4:0;
        for(U i=0;i<N;i++)
            v[i]=coeff*x[i]-2*a[i]-13*b[i]-12*c[i]+12*d[i];
        for(U i=0;i<N;i++)if(a[i]||b[i]){
            Wide z=a[i]+b[i];
            for(U k:turns[i])v[k]+=z;
            if(b[i])for(U k:pairsTo[i])v[k]-=b[i];
        }
        Wide t=n==1?16*m:n==2?208*m:12*(m1+m2);
        check(sum(v)==t,"normal path mass");
        for(U i=0;i<N;i++){check(v[i]>=0,"recurrence");all[i]+=v[i];}
        m2=m1;m1=t;d.swap(c);c.swap(b);b.swap(a);a.swap(v);
    }
    if(last)*last=std::move(a);
    return all;
}
void need(Vec v,Wide target,const string& label){
    sort(v.begin(),v.end(),greater<Wide>());
    Wide sum=0;U k=0;
    while(k<N&&sum<target)sum+=v[k++];
    check(sum>=target,"insufficient");
    cout<<"minimum "<<label<<" "<<k<<" "<<decimal(sum-v[k-1])<<" "<<decimal(target)
        <<" "<<decimal(sum)<<"\n";
}
Vec report(const Vec& prefix,const vector<U>& selected,const string& name){
    Vec w(N);
    for(U i:selected){
        check(i<N&&prefix[i]>0&&!w[i],"invalid meeting set");w[i]=prefix[i];
    }
    Vec v=ballMass(w,10);
    U weakest=0,shortfalls=0;
    Wide limit=0,omitted=0;
    for(U i=0;i<N;i++){
        Wide count=perEdge*(48/orderH[i]);
        limit+=min(count,v[i]);
        if(v[i]<count){
            shortfalls++;
            omitted+=(count-v[i]+48*11520-1)/(48*11520);
        }
        if(v[i]*orderH[i]<v[weakest]*orderH[weakest])weakest=i;
    }
    cout<<"selection "<<name<<" "<<selected.size()<<" "<<decimal(sum(v))<<" "
        <<decimal(limit)<<" "<<shortfalls<<" "<<decimal(omitted)<<" "<<weakest
        <<" "<<decimal(v[weakest])<<" "<<decimal(perEdge*(48/orderH[weakest]))<<endl;
    return v;
}
void improve(const Vec& prefix,const vector<U>& order,U steps){
    Vec x(N),history(N);
    for(U i=0;i<26;i++)x[order[i]]=1;
    vector<U> ids(N);
    iota(ids.begin(),ids.end(),0u);
    for(U k=0;k<=steps;k++){
        auto v=ballMass(x,10);
        for(U i=0;i<N;i++)v[i]*=prefix[i]*orderH[i];
        auto high=[&](U i,U j){return v[i]==v[j]?i<j:v[i]>v[j];};
        partial_sort(ids.begin(),ids.begin()+128,ids.end(),high);
        Wide needed=sum(x)*perEdge*48,s=0;
        U n=0;while(n<128&&s<needed)s+=v[ids[n++]];
        check(s>=needed,"too many");
        cout<<"round "<<k<<" "<<n<<" "<<decimal(s-v[ids[n-1]])<<" "
            <<decimal(needed)<<" "<<decimal(s);
        for(U i=0;i<N;i++)if(x[i])cout<<" "<<i<<"*"<<decimal(x[i]);
        cout<<endl;
        if(k==steps)break;
        Vec left(N);
        for(U i=0;i<n;i++)left[ids[i]]=prefix[ids[i]];
        auto y=ballMass(left,10);
        for(U i=0;i<N;i++){
            s-=y[i]*orderH[i]*x[i];history[i]+=y[i]*orderH[i];
        }
        check(s==0,"dual");
        partial_sort(ids.begin(),ids.begin()+4,ids.end(),[&](U i,U j){
            return history[i]==history[j]?i<j:history[i]<history[j];
        });
        for(U i=0;i<4;i++)++x[ids[i]];
    }
}
void analyse(const string& path,const vector<U>& selected,U steps){
    prepareGraph();
    Vec layer;
    auto prefix=ballMass(unit(edgeOf(solved)),13,&layer);
    ifstream in(path);
    U f,h;L l,q,r;
    for(U i=0;i<N;i++){
        check(bool(in>>f>>h>>l>>q>>r)&&i==f&&orderH[i]==h&&layer[i]==r,"independent d13");
    }
    Wide n=0;for(auto j:orderH)n+=48/j;
    check(n==19958400,"edge mass");
    Wide a0=1,a1=16,paths=17;
    for(int d=2;d<=10;d++){
        Wide next=d==2?208:12*(a0+a1);
        paths+=next;a0=a1;a1=next;
    }
    Vec v=prefix;
    for(auto& a:v)a*=paths;
    need(v,total,"all");
    vector<U> order(N);
    iota(order.begin(),order.end(),0u);
    sort(order.begin(),order.end(),[&](U i,U j){
        return v[i]==v[j]?i<j:v[i]>v[j];
    });
    Vec sample=report(prefix,selected,"sample");
    vector<U> largest(order.begin(),order.begin()+selected.size());
    Vec reaches=report(prefix,largest,"largest");
    sort(order.begin(),order.end(),[&](U i,U j){
        Wide x=reaches[i]*orderH[i],y=reaches[j]*orderH[j];
        return x==y?i<j:x<y;
    });
    // Weight the k weakest target orbits equally. Reciprocity lets one
    // reverse propagation test every possible selection of meetings.
    for(U k:{1u,26u,512u,8192u,65536u}){
        Vec x(N);
        Wide y=0,z=0;
        for(U i=0;i<k;i++){
            U j=order[i];x[j]=1;
            y+=reaches[j]*orderH[j];z+=sample[j]*orderH[j];
        }
        auto rev=ballMass(x,10);
        for(U i=0;i<N;i++)rev[i]*=prefix[i]*orderH[i];
        for(U f:largest)y-=rev[f];
        for(U f:selected)z-=rev[f];
        check(!y&&!z,"forward/reverse mismatch");
        need(std::move(rev),perEdge*48*k,to_string(k));
    }
    if(steps)improve(prefix,order,steps);
}
}
int main(int argc,char** argv)try{
    check(argc>6,"model bodies n scores rounds groups...");
    threads=1;
    many::init(argv[1],argv[2],stoul(argv[3]));
    vector<U> groups;
    for(int i=6;i<argc;i++)groups.push_back(stoul(argv[i]));
    auto steps=stoul(argv[5]);check(steps<=64,"too many rounds");
    capacity::analyse(argv[4],groups,steps);
    return 0;
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
