// Cross-check every colour class from the actual two continuations,
// then compare every signature pair with the compressed index.
#define FAMILY_PALETTE81_LIBRARY
#include "family_wave_palette81.cpp"
namespace verifyAll {
using namespace cover81;
vector<vector<U>> passes[2];
vector<U> multiplicity[2];
void verifySide(U side){
    auto row=side?bx:multi::ix;
    vector<pair<Site,Site>> perms;
    for(const auto& r:all){
        Site p=a.moves[8],q=id;
        for(B m:r.path)p=applyMove(p,a.moves[m]);
        for(B m:original(r.h).substr(1))q=applyMove(q,a.moves[m]);
        require(equal(p.begin(),p.begin()+36,q.begin()));
        perms.emplace_back(p,q);
    }
    auto& hits=passes[side];auto& weight=multiplicity[side];
    hits.resize(rows[side].rep.size());weight.resize(hits.size());
    Row<12> labels{};U count=0;array<U,4> used{};
    auto visit=[&](auto&& self,int j,U n)->void{
        if(j<12){
            for(U z=0;z<min(4u,n+1);z++)if(used[z]<3){
                used[z]++;labels[j]=z;
                self(self,j+1,max(n,z+1));used[z]--;
            }
            return;
        }
        Site s=id;for(U i=0;i<12;i++)s[row[i]]=labels[i];
        vector<U> v;
        for(U k=0;k<all.size();k++){
            auto& [p,q]=perms[k];
            U i=0;
            while(i<12&&s[p[row[i]]]==s[q[row[i]]])i++;
            if(i==12)v.push_back(k);
        }
        U tag=~0u;Row<4> ren{0,1,2,3};
        do{
            U x=0;
            for(U k=0;k<12;k++)x|=ren[labels[k]]<<(2*k);
            U d=rows[side].lookup[x];require(d<hits.size());
            if(tag==~0u)tag=d;
            require(tag==d);
            count++;
        }while(next_permutation(ren.begin(),ren.end()));
        if(!weight[tag])hits[tag]=v;
        require(hits[tag]==v);weight[tag]+=24;
    };
    visit(visit,0,0);
    require(count==369600&&*min_element(weight.begin(),weight.end())>0);
    cout<<"side "<<side<<" rows "<<count<<" direct_tests "<<15400*all.size()<<" elapsed "<<now()<<endl;
}
void audit(){
    verifySide(0);verifySide(1);
    vector<vector<U>> destination(all.size());
    for(U y=0;y<passes[1].size();y++)for(auto j:passes[1][y])destination[j].push_back(y);
    U m=passes[1].size();
    vector<Flags> expected(m);vector<L> hist(pool.size());L total=0;
    for(U x=0;x<passes[0].size();x++){
        fill(expected.begin(),expected.end(),Flags{});
        for(auto j:passes[0][x]){
            U pos=bit(all[j].k,all[j].h);
            for(auto y:destination[j])mark(expected[y],pos);
        }
        for(U y=0;y<m;y++){
            U z=tags[x*m+y];
            require(expected[y]==pool[z]);
            L n=L(multiplicity[0][x])*multiplicity[1][y];
            hist[z]+=n;total+=n;
        }
    }
    require(total==369600ULL*369600);
    cout<<"checked "<<tags.size()<<" palettes "<<total<<" elapsed "<<now()<<endl;
    for(U k=0;k<2;k++){
        L gains=0,help=0,peak=0;U maxGain=0;
        for(U i=0;i<pool.size();i++){
            require(hist[i]>0);
            U n=gain[i][k];
            gains+=hist[i]*n;help+=n?hist[i]:0;
            if(n>maxGain){peak=0;maxGain=n;}
            if(n==maxGain)peak+=hist[i];
        }
        cout<<"tier "<<k<<" helped "<<help<<" repairs "<<gains<<" max "<<maxGain<<" attaining "<<peak<<endl;
    }
}
}
int main(int argc,char** argv)try{
    using namespace verifyAll;
    require(argc==4);setup(argv[1],argv[2]);init();initTr();readRules(argv[3]);analyse();indexMasks();
    audit();
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
