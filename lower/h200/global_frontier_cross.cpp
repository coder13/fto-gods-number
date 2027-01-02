// Cross-axis coalescing. Pull back all selected one-turn neighbours of
// a destination pattern. Equal full states via different axes can share
// every subsequent turn. Their union allows the whole radius eleven.
#define FRONTIER_AXIS_LIBRARY
#include "global_frontier_axis.cpp"

struct Cross : Axis {
    struct Hit { State state; U code; };
    vector<Hit> join;
    struct Change {I all=0,weak=0,count=0;};
    vector<Change> events;
    U labels[8]={0,1,2,2,3,3,1,0};
    L scans=0;
    // Number of continuations through 11 from p starting off each axis.
    array<L,4> avoid(U i){
        array<L,4> result{};
        for(U axis=0;axis<4;axis++){
            int a=0,b=7;
            while(labels[a]!=axis)a++;
            while(labels[b]!=axis)b--;
            check(a<b&&!allow[b][a],"commuting faces");
            Grid bucket;
            for(int z=0;z<9;z++){
                int m=z%3?a+8*(z%3-1):16,n=z/3?b+8*(z/3-1):16;
                bucket[z]=owner[sh[m][0]->apply(sh[n][0]->apply(rep[i]))]>>6;
            }
            L counts[12][9]{};
            for(int d=0;d<=11;d++)for(int z=0;z<9;z++){
                I ways=hard[d][bucket[z]];
                for(int w=0;w<9;w++){
                    int c=distance(z,w);
                    if(c&&c<=d)ways-=counts[d-c][w];
                }
                check(ways>=0&&ways<=unrestricted[d],"bad avoidance");
                counts[d][z]=ways;
            }
            result[axis]=counts[11][0];
        }
        return result;
    }
    void scan(U i){
        U possible=0;size_t total=0;
        for(int m=0;m<16;m++){
            U r=priority[graph[i][m]];
            if(r!=nil){
                possible|=1<<labels[m%8];
                total+=items[r].n;
            }
        }
        if(__builtin_popcount(possible)<2)return;
        auto allowed=avoid(i);
        join.clear();join.reserve(total);scans+=total;
        for(int m=0;m<16;m++){
            U code=owner[sh[m][0]->apply(rep[i])],a=code%64;
            U r=priority[code>>6];
            if(r==nil)continue;
            const auto& p=pull[a][m];
            for(const auto& x:seeds[r]){
                const auto& c=paint[a][x[p[24]]-24];
                State y;for(int j=0;j<60;j++)y[j]=c[x[p[j]]];
                join.push_back({y,4*r+labels[m%8]});
            }
        }
        check(total==join.size(),"incoming");
        sort(join.begin(),join.end(),[](const Hit& x,const Hit& y){
            return x.state==y.state?x.code<y.code:x.state<y.state;
        });
        for(U lo=0,hi;lo<join.size();lo=hi){
            hi=lo+1;
            while(hi<join.size()&&join[hi].state==join[lo].state)hi++;
            if(hi-lo<=1)continue;
            U end=priority[i];
            if(end!=nil&&!binary_search(seeds[end].begin(),seeds[end].end(),join[lo].state))end=nil;
            U mask=0;
            I all=0,weak=0;
            for(U h=lo;h<hi;h++){
                auto code=join[h].code;
                U start=code/4,axis=code%4;
                if(start>=end)break;
                if(mask&(1U<<axis))continue;
                if(!mask){
                    all=I(unrestricted[11])-upto[11];
                    weak=I(allowed[axis])-hard[11][i];
                }else{
                    // With two distinct incoming axes every normal tail
                    // is allowed by at least one of the two alternatives.
                    all+=unrestricted[11];weak+=allowed[axis];
                    check(all>=0&&weak>=0,"union overcount");
                    auto apply=[&](U j,I mass){
                        events[j].all+=mass*all;
                        events[j].weak+=mass*weak;
                        events[j].count+=mass;
                    };
                    apply(start,weight[i]);
                    if(end!=nil)apply(end,-I(weight[i]));
                    all=weak=0;
                }
                mask|=1U<<axis;
            }
        }
    }
    void runCross(U count,U weak){
        k=count;build(true);prepareMaps();load();
        upper.resize(rep.size());
        ifstream f("catalog-rank",ios::binary);
        for(U i=0;i<rep.size();i++){
            U r[8];read(f,r);check(r[0]==rep[i],"rank");upper[i]=r[4];
        }
        input();
        target=owner.at(weak)>>6;
        check(rep[target]==weak,"target");
        layers(true,target);
        for(int d=0;d<12;d++)
            unrestricted[d]=upto[d]-(d?4*unrestricted[d-1]:0)-(d>1?4*unrestricted[d-2]:0);
        events.resize(k+1);
        for(U i=0;i<rep.size();i++){
            scan(i);
            if(i%1000000==0)cerr<<"scan "<<i<<" "<<scans<<" "<<seconds()<<endl;
        }
        Change saved;
        for(U j=1;j<=k;j++){
            saved.all+=events[j].all;saved.weak+=events[j].weak;saved.count+=events[j].count;
            check(saved.weak%weight[target]==0,"target multiplicity");
            cout<<j<<" "<<rep[items[j].i]<<" "<<dec(saved.count)<<" "<<dec(saved.all)
                <<" "<<dec(saved.weak/weight[target])<<"\n";
        }
        check(bool(cout),"write");
        cerr<<"done "<<scans<<" "<<seconds()<<endl;
    }
};
int main(int argc,char** argv)try{
    check(argc==3,"expected count and target");
    init();Cross c;c.runCross(stoul(argv[1]),stoul(argv[2]));
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
