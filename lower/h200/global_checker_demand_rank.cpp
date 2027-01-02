// Cost proxy only. Count normal paths from the 25 initial edge orbits,
// once with a unit per requested class and once with a unit per family.
#define FAMILY_WAVE_MANY_LIBRARY
#include "family_wave_many.cpp"
namespace score {
using namespace many;
vector<L> walks(const vector<L>& initial,int depth,bool cumulative=false){
    vector<DP> prev(N);
    vector<L> totalByEdge=cumulative?initial:vector<L>();
    L scale=0;
    for(U i=0;i<N;i++){scale+=initial[i];prev[i].n=initial[i];}
    L a=0,b=1;
    for(int d=1;d<=depth;d++){
        vector<DP> curr(N);
        L total=0;
        for(U f=0;f<N;f++){
            auto& y=curr[f];
            for(auto j:incoming[f]){
                auto& x=prev[j.from];
                U m=j.m&7,z=renameMove[j.g][j.m]&7;
                L single=x.n-x.axis[axisId[m]];
                L cnt=single+x.allowed[m];
                y.n+=cnt;y.axis[axisId[z]]+=cnt;
                if(m<opposite[m])y.allowed[opposite[z]]+=single;
            }
            total+=y.n;
            if(cumulative)totalByEdge[f]+=y.n;
        }
        L t=d==1?16:d==2?208:12*(a+b);
        check(total==t*scale,"layer mass");
        a=b;b=t;prev=std::move(curr);
    }
    if(cumulative)return totalByEdge;
    vector<L> out(N);
    for(U i=0;i<N;i++)out[i]=prev[i].n;
    return out;
}
// Independent forward recurrence for the optional global capacity check.
// The final weighted products and sorting use Python arbitrary integers.
void weights(){
    vector<L> goals(N),home(N);
    home[edgeOf(solved)]=1;
    U i,n;L mass=0;
    while(cin>>i){
        check(bool(cin>>n)&&i<N&&n>0&&!goals[i],"weight");
        mass+=n;check(mass<=1000,"mass");
        goals[i]=n;
    }
    check(mass&&cin.eof(),"weights");
    auto p=walks(home,13,true),t=walks(goals,10,true);
    for(U j=0;j<N;j++)cout<<j<<" "<<U(orderH[j])<<" "<<p[j]<<" "<<t[j]<<"\n";
}
void rank(){
    vector<L> q(N),b(N),s(N);
    for(auto& x:targets)b[edgeOf(x.body)]++;
    s[edgeOf(solved)]=1;
    State x;U n=0;
    while(cin.read((char*)&x,60)){q[edgeOf(x)]++;n++;}
    check(cin.eof()&&!cin.gcount()&&n>0,"target file");
    auto r=walks(s,13),t=walks(q,10),l=walks(b,10);
    for(U i=0;i<N;i++)
        cout<<i<<" "<<U(orderH[i])<<" "<<l[i]<<" "<<t[i]<<" "<<r[i]<<"\n";
}
}
int main(int argc,char** argv)try{
    threads=1;
    bool weighted=argc==5&&string(argv[4])=="--weights";
    check(argc==4||weighted,"model, canonical bodies, number [--weights]");
    many::init(argv[1],argv[2],stoul(argv[3]));
    if(weighted)score::weights();else score::rank();
    cerr<<"time "<<seconds()<<endl;
    return 0;
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
