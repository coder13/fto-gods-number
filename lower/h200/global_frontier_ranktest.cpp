// Test ranked plans at every centre pair. Read the distinct counts
// from global_frontier_rank. No need to materialize the suffix joins.
#define FRONTIER_GATES_LIBRARY
#include "global_frontier_gates.cpp"
struct CheckPlans : Gates {
    struct Choice {U i,p,n,f;I value;};
    void run(U weak){
        build(true);
        string label,cap;U k,p,mass,raw,f,u8,u9,n9,d,n;
        check(bool(cin>>label>>k>>cap>>p)&&label=="limit"&&p<range,"header");
        vector<Choice> rows;
        Row seen(rep.size());
        while(cin>>p>>mass>>raw>>f>>u8>>u9>>n9>>d>>n){
            U i=owner.at(p)>>6;
            check(rep[i]==p&&weight[i]==mass&&dist[i]==d&&!seen[i]++,"orbit");
            check(n9<=n&&n<=min(raw,min(u8,u9)),"row bounds");
            I value=I(n)*mass*(upto[12]+I(range/4)*f);
            rows.push_back({i,p,n,f,value});
        }
        check(cin.eof()&&rows.size()>=k&&k>=4096,"truncated input");
        sort(rows.begin(),rows.end(),[](Choice x,Choice y){
            return x.value==y.value?x.p<y.p:x.value>y.value;
        });
        Row seed(rep.size());I a=0,b=0,h=0;
        U target=nil;
        if(weak!=nil){
            target=owner.at(weak)>>6;
            check(rep[target]==weak,"target must be a representative");
            layers(true,target);
        }
        for(U j=0;j<4096;j++){
            auto r=rows[j];
            seed[r.i]=r.n;
            a+=I(r.n)*weight[r.i]*upto[12];
            b+=I(r.n)*weight[r.i]*r.f;
            if(target!=nil){
                I add=I(r.n)*weight[r.i]*hard[12][r.i];
                check(add%weight[target]==0,"nonintegral image");
                I previous=h;h+=add/weight[target];
                if(h>=perPair){
                    cout<<weak<<" "<<int(weight[target])<<" "<<j+1<<" "<<dec(previous)<<" "<<dec(h)<<endl;
                    test(seed,12,j+1,a,b);
                    return;
                }
            }else if(j+1==256||j+1==1536||j+1==4096)test(seed,12,j+1,a,b);
        }
        check(target==nil,"not enough capacity");
    }
};
int main(int argc,char** argv)try{
    check(argc<=2,"optional target index");
    init();CheckPlans c;c.run(argc==2?stoul(argv[1]):nil);
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
