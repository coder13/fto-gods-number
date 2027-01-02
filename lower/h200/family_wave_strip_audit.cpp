// Verify certificates for normal, shifted entries. Start with the shortest
// supplied entry, so at most 32 targets per block still need a direct check.
#define FAMILY_FOLD_AUDIT_LIBRARY
#include "family_wave_fold_audit.cpp"
namespace audit6 {
using namespace checkfold;
constexpr U turns[]={0,1,2,5,8,9,10,13};
U shift(const string& w){
    U x=0,t=0;
    for(B m:w){
        U k=find(faces.begin(),faces.end(),m%8)-faces.begin();require(k<4);
        k+=4*(m>=8);x=arc[x][k];t=nextT[t][k];
    }
    return T*x+t;
}
U add(U x,U y){return T*fast(x/T,y/T)+diff[x%T][diff[0][y%T]];}
U reverseOf(U x){return invCore[x/T]*T+diff[0][x%T];}
using Plan=vector<pair<U,U>>;
map<Plan,bool> plans;
L fastChecks=0,slowChecks=0,exceptions=0;
void validate(Plan plan){
    sort(plan.begin(),plan.end());
    if(!plans.emplace(plan,true).second)return;
    auto composeCheck=[](U a,U b,U c){
        require(applyMove(tail60[a],tail60[b])==tail60[c]);
        require(applyMove(tail72[a],tail72[b])==tail72[c]);
    };
    // The old 2489-miss calculation as an independent control, factoring
    // out the prefix completely. It tests the alternative in forward order.
    for(U x:miss){
        bool found=false;
        for(auto [n,h]:plan){
            U t=0;
            for(U f:unit)t+=f*((h%T/f+x%T/f)%3);
            U q=fast(h/T,x/T)*T+t;
            if(cost[q]+n>23)continue;
            composeCheck(h,x,q);found=true;break;
        }
        require(found);slowChecks++;
    }
    auto [n,h]=plan.front();require(n<=13);
    if(n<=12)return;
    auto r=reverseOf(h);composeCheck(r,h,0);composeCheck(h,r,0);
    for(U z:far){
        U x=add(r,z);
        composeCheck(h,x,z);fastChecks++;
        if(cost[x]<=9)continue;
        bool ok=false;
        for(auto [k,t]:plan){
            U q=add(t,x);if(k+cost[q]>23)continue;
            composeCheck(t,x,q);ok=true;break;
        }
        require(ok);exceptions++;
    }
}
void auditFile(const string& file,const string& old){
    ifstream src(file),prior(old);require(bool(src)&&bool(prior));
    string line;set<L> past;
    while(getline(prior,line)){
        istringstream row(line);L t;require(bool(row>>t));
        auto s=follow(a.goals[frame(t,13)],pathTo(t)+char(0),a);
        past.insert(entry(s,14)>>16);
    }
    set<L> keys[8];Site edge[8];U overlap=0,count=0,quick=0,joint=0;
    while(getline(src,line)){
        istringstream row(line);
        U i;L t;require(bool(row>>i>>t)&&i<8&&t>>60==13);
        auto p=pathTo(t)+char(turns[i]);U g=frame(t,13);
        for(U j=1;j<p.size();j++){
            U m=p[j-1],n=p[j];
            require(m%8!=n%8&&(m%8<n%8||applyMove(a.moves[m],a.moves[n])!=applyMove(a.moves[n],a.moves[m])));
        }
        auto s=follow(a.goals[g],p,a);auto x=follow(b.goals[g],p,b);
        require(projection.project(x)==s);
        if(keys[i].empty())edge[i]=s;
        require(equal(s.begin()+24,s.begin()+36,edge[i].begin()+24));
        L key=entry(s,14)>>16;
        require(keys[i].insert(key).second);overlap+=!i&&past.count(key);
        Plan plan;
        string q,h;
        while(row>>q){
            require(bool(row>>h));
            auto v=parse(q),w=parse(h);require(v.size()<=13&&w.size()<=11);
            U z=shift(w);auto y=follow(a.goals[g],v,a);auto r=follow(b.goals[g],v,b);
            require(projection.project(r)==y&&applyMove(y,tail60[z])==s&&applyMove(r,tail72[z])==x);
            plan.emplace_back(v.size(),z);
        }
        require(plan.size()==1||plan.size()==2);validate(plan);
        quick+=min_element(plan.begin(),plan.end())->first<=12;
        joint+=plan.size()==2;count++;
    }
    require(src.eof()&&prior.eof());
    cout<<"blocks "<<count<<" quick "<<quick<<" joint "<<joint<<" overlap "<<overlap<<" elapsed "<<now()<<endl;
}
void freeRules(const string& file){
    ifstream f(file);string line;set<string> seen;
    U pairs=0;
    while(getline(f,line)){
        istringstream row(line);string p,q,h;require(bool(row>>p)&&seen.insert(p).second);
        auto v=parse(p);require(v.size()==6&&v.back()==0);
        Plan plan;
        while(row>>q){
            require(bool(row>>h));
            auto u=parse(q),w=parse(h);require(u.size()<=5);
            U z=shift(w);
            require(follow(id,v,a)==applyMove(follow(id,u,a),tail60[z]));
            require(follow(tail72[0],v,b)==applyMove(follow(tail72[0],u,b),tail72[z]));
            plan.emplace_back(8+u.size(),z);
        }
        require(plan.size()==1||plan.size()==2);pairs+=plan.size()==2;validate(plan);
    }
    require(f.eof());cout<<"free "<<seen.size()<<" pairs "<<pairs<<" elapsed "<<now()<<endl;
}
}
int main(int argc,char** argv)try{
    using namespace audit6;
    require(argc==8);setup(argv[1],argv[2]);init();prepare();initTr();tables();
    freeRules(argv[3]);
    for(U i=0;i<2;i++)auditFile(argv[4+i],argv[6+i]);
    cout<<"plans "<<plans.size()<<" direct "<<slowChecks<<" shifted "<<fastChecks
        <<" secondary "<<exceptions<<" elapsed "<<now()<<endl;
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
