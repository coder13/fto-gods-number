// Independent forward summation of the fixed-edge volume. No inverse
// corner lookup, shape table, or multiplication by setup multiplicities.
#define FAMILY_WAVE_FREE_LIBRARY
#include "family_wave_free.cpp"
namespace {
void auditPull(){
    // Check all 132,710,400 entries against sticker-site composition.
    for(int i=0;i<C;i++){
        Row<24> inv{};
        for(int j=0;j<24;j++)inv[cornerSite[i][j]]=j;
        for(int j=0;j<C;j++){
            auto& x=corners[pull[i][j]];
            for(int k=0;k<24;k++)require(x[k]==corners[j][inv[k]]);
        }
    }
}
void audit(const string& path,int jobs,array<L,C>& total){
    Bank bank;
    Site edges;
    bank.readLeft(path,edges);
    auto values=bank.loadValues(path,edges,jobs);
    array<U,C> hist{};
    for(L v:values)hist[v%C]++;
    double prepared=seconds();
    vector<array<U,C>> transformed(K);
    vector<bool> seen(K);
    for(auto& p:bank.left)if(!seen[p.g]){
        auto g=p.g;seen[g]=true;
        for(int k=0;k<C;k++){
            Row<24> x;
            for(int j=0;j<24;j++)x[j]=ic[g][corners[k][ip[g][j]]];
            S i=lookup.at(code(x));require(corners[i]==x);
            transformed[g][i]+=hist[k];
        }
    }
    vector<array<L,C>> tally(jobs);vector<thread> pool;
    for(int j=0;j<jobs;j++)pool.emplace_back([&,j]{
        auto& out=tally[j];
        for(U i=j;i<bank.left.size();i+=jobs){
            auto& p=bank.left[i];
            auto& mass=transformed[p.g];auto& q=pull[p.w];
            for(int k=0;k<C;k++)out[q[k]]+=mass[k];
        }
    });
    for(auto& t:pool)t.join();
    L sum=0;
    for(auto& h:tally)for(int k=0;k<C;k++){total[k]+=h[k];sum+=h[k];}
    require(sum==L(bank.nleft)*values.size());
    cerr<<"volume "<<sum<<" sum_s "<<seconds()-prepared<<" elapsed "<<seconds()<<endl;
}
}
int main(int argc,char** argv)try{
    require(argc==8);
    int jobs=stoi(argv[5]);require(jobs>=1&&jobs<=4);
    setup(argv[1],argv[2]);init();
    ifstream panel(argv[3]);string s;require(bool(panel>>s));variants(s,target);
    for(int i=36;i<60;i++)require(target[0][i]>=36&&target[0][i]<44&&
        side[target[0][i]-36]==side[a.goals[0][i]-36]);
    auditPull();
    array<L,C> total{};
    audit(argv[6],jobs,total);audit(argv[7],jobs,total);
    ofstream f(argv[4]);for(auto n:total)f<<n<<"\n";
    require(f.flush().good());
    return 0;
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
