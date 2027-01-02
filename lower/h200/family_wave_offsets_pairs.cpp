// All balanced colour pairs that let two entries close a checkerboard block.
// Partition a rectangle by the first shortcut that repairs the current gap.
#define FAMILY_PALETTE81_LIBRARY
#include "family_wave_palette81.cpp"
#include <bitset>
namespace two {
using namespace cover81;
constexpr U P=15400;
using Set=bitset<P>;
Set same[12][12];
vector<U> examples;
void makeSets(){
    Row<12> z{};U used[4]{};
    auto rec=[&](auto&& self,U j,U n)->void{
        if(j==12){
            U x=0;
            for(U i=0;i<12;i++){
                x|=U(z[i])<<(2*i);
                for(U k=0;k<12;k++)if(z[i]==z[k])same[i][k].set(examples.size());
            }
            examples.push_back(x);return;
        }
        for(U k=0;k<min(4u,n+1);k++)if(used[k]<3){
            used[k]++;z[j]=k;self(self,j+1,max(n,k+1));used[k]--;
        }
    };
    rec(rec,0,0);require(examples.size()==P);
}
struct Term{Set a,b;};
using Clause=vector<Term>;
struct Query{U x,y;L weight;};
vector<Clause> clauses;
Set cond(const Test& r,U c){
    Set v;v.set();
    for(auto [i,j]:r.eq)v&=same[aa[c].site[i/2]][aa[c].site[j/2]];
    return v;
}
vector<Set> allowed[2];
L calls;
L countPairs(U level,const Set& a,const Set& b,bool transpose){
    calls++;
    if(level==clauses.size())return a.count()*b.count();
    auto& list=clauses[level];
    // Branch only on the first row. For a fixed choice, OR all passing
    // second-row sets before descending to the next hole.
    auto branch=[&](auto&& self,U pos,const Set& left,const Set& right)->L{
        for(;pos<list.size();pos++){
            auto& t=list[pos];
            const Set& x=transpose?t.b:t.a;
            const Set& y=transpose?t.a:t.b;
            Set next=right|(b&y);
            if(next==right)continue;
            Set hit=left&x;
            if(hit.none())continue;
            L total=0;
            if(next==b)total=countPairs(level+1,hit,b,transpose);
            else total=self(self,pos+1,hit,next);
            if(left!=hit)total+=self(self,pos+1,left^hit,right);
            return total;
        }
        return right.none()?0:countPairs(level+1,left,right,transpose);
    };
    return branch(branch,0,a,Set{});
}
L compute(U d,U i,U j,bool transpose){
    vector<Query> q;
    auto& gaps=keep[i][j][d];
    if(gaps.empty())return L(P)*P;
    auto weight=[](U level,U h){
        L v=0;
        for(auto r:options[level][at[h]])
            v+=allowed[0][all[r].x].count()*allowed[1][all[r].y].count();
        return v;
    };
    for(auto h:gaps){
        U y=fast(d,h/T)*T+h%T;
        L w=weight(i,h)+weight(j,y);
        if(w==0)return 0;
        q.push_back({h,y,w});
    }
    sort(q.begin(),q.end(),[](auto x,auto y){return x.weight<y.weight;});
    clauses.clear();
    for(auto [x,y,w]:q){
        auto& clause=clauses.emplace_back();
        for(auto r:options[i][at[x]])clause.push_back({allowed[0][all[r].x],allowed[1][all[r].y]});
        for(auto r:options[j][at[y]])clause.push_back({cond(conditions[0][all[r].x],invCore[d]),allowed[1][all[r].y]});
    }
    Set z;z.set();
    return countPairs(0,z,z,transpose);
}
// Independent control on selected shifts. Replay both corner coordinates
// and use the verified palette index directly for all 15400^2 assignments.
L directCount(U d,U i,U j){
    vector<pair<U,U>> holes;
    for(U h:(i?far:miss)){
        U z=T*compose(d,h/T)+h%T;
        if(cost[z]>9+j)holes.emplace_back(bit(i,h),bit(j,z));
    }
    require(holes.size()==keep[i][j][d].size());
    vector<U> names;
    for(U x:examples)names.push_back(rows[1].lookup[x]);
    L total=0;
    for(U x:examples){
        auto first=&tags[rows[0].lookup[x]*rows[1].rep.size()];
        auto second=&tags[rows[0].lookup[permute(x,invCore[d],0)]*rows[1].rep.size()];
        for(U y:names){
            auto& p=pool[first[y]];auto& q=pool[second[y]];
            bool ok=true;
            for(auto [h,z]:holes)if(!(((p[h>>6]>>(h%64))|(q[z>>6]>>(z%64)))&1)){
                ok=false;break;
            }
            total+=ok;
        }
    }
    return total;
}
void go(const string& output,bool transpose,bool check){
    makeSets();require(invCore[0]==0);
    for(U side=0;side<2;side++)for(auto& c:conditions[side])allowed[side].push_back(cond(c,0));
    ofstream out(output);
    for(U i=0;i<=1;i++)for(U j=i;j<=1;j++){
        U old=0,possible=0,impossible=0,maxGaps=0;
        L extra=0,best=0;calls=0;
        vector<L> counts(C);
        for(U d=1;d<C;d++){
            L n=compute(d,i,j,transpose);counts[d]=n;
            require(n<=L(P)*P);
            if(keep[i][j][d].empty())old++;
            else if(n){
                possible++;extra+=n;best=max(best,n);
                maxGaps=max(maxGaps,U(keep[i][j][d].size()));
                out<<i<<" "<<j<<" "<<d<<" "<<n<<"\n";
            }else impossible++;
        }
        if(i==j)for(U d=1;d<C;d++)require(counts[d]==counts[invCore[d]]);
        cout<<"i "<<i<<" j "<<j<<" direct "<<old<<" possible "<<possible<<" impossible "<<impossible
            <<" max_gaps "<<maxGaps<<" extra "<<extra*576<<" best "<<best*576<<" calls "<<calls<<" elapsed "<<now()<<endl;
        if(check&&possible){
            U largest=0,deep=0,fail=0;
            for(U d=1;d<C;d++)if(!keep[i][j][d].empty()){
                if(counts[d]==best)largest=d;
                if(counts[d]&&keep[i][j][d].size()==maxGaps)deep=d;
                if(!counts[d]&&(!fail||keep[i][j][d].size()<keep[i][j][fail].size()))fail=d;
            }
            for(U d:set<U>{largest,deep,fail}){
                require(d&&directCount(d,i,j)==counts[d]);
                cout<<"control "<<d<<" tier "<<j<<" gaps "<<keep[i][j][d].size()
                    <<" count "<<counts[d]<<" elapsed "<<now()<<endl;
            }
        }
    }
    out.close();require(bool(out));
}
}
int main(int argc,char** argv)try{
    using namespace two;
    require(argc==6);setup(argv[1],argv[2]);init();prepare();initSide();initTr();
    readRules(argv[3]);slice::compile();
    int mode=stoi(argv[5]);require(mode>=0&&mode<=2);
    if(mode==2){analyse();indexMasks();}
    go(argv[4],mode==1,mode==2);
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
