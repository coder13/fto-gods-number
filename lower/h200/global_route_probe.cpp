// Correlated route failures against the same frozen population, with no new search.
#define FTO_RING_LIBRARY
#include "global_ring.cpp"
using namespace std;
static map<Edge,int> mask;
static int selected(const Body& b){
    Edge e;copy_n(b.begin(),12,e.begin());
    return mask[e];
}
static void loadPairs(int k){
    ifstream in("pairs"+to_string(k)+".txt");string s;
    while(in>>s){
        Edge e=readhex<12>(s),v{};
        for(int j=0;j<12;j++){check(e[j]<12,"bad edge");v[e[j]]=j+24;e[j]+=24;}
        auto best=v;
        for(U g=0;g<G;g++)best=min(best,transformRow(v,g));
        check(e<=best&&!(mask[e]&(1<<k)),"duplicate or reversed pair");
        mask[e]|=1<<k; mask[best]|=1<<k;
    }
    check(in.eof(),"missing pair list");
}
// The upper nibble holds positive evidence for each of four nested plans.
// A source must have a <=22 certificate, regardless of any other flag.
static void unionCounts(){
    vector<pair<const Body*,Mask*>> starts;
    for(auto& [b,w]:bank){
        bool active=false;
        for(auto& flag:w.flags){
            flag&=15;
            active|=bool(flag&2);
        }
        if(active&&selected(b))starts.emplace_back(&b,&w.flags);
    }
    for(auto [b,src]:starts){
        B markBits=selected(*b)<<3;
        vector<U> indices;
        for(U i=0;i<N;i++)if((*src)[i]&2){
            (*src)[i]|=markBits;
            indices.push_back(i);
        }
        for(B m=0;m<16;m++){
            auto d=plan(moved(*b,m));
            for(auto i:indices)mark(d,turns[m][i],markBits);
        }
    }
    closeAll();
    Count full[4],sample[4],base;
    for(auto& [b,w]:bank){
        auto h=stabilizer(b);
        bool original=w.flags[0]&4;
        if(original)base.add(w.flags,h,4);
        for(int i=0;i<4;i++){
            full[i].add(w.flags,h,16<<i);
            if(original)sample[i].add(w.flags,h,16<<i);
        }
    }
    base.print("base");
    for(int i=0;i<4;i++){
        full[i].print("full"+to_string(i+1));
        sample[i].print("sample"+to_string(i+1));
    }
}
int main(){
    model();rev.reserve(17000000);
    for(int k=1;k<=4;k++)loadPairs(k);
    full();closeAll();
    ifstream input("individual.tsv");
    singles(input);closeAll();singles(input);closeAll();
    string s;check(!(input>>s)&&replayed==16738317,"input population");
    propagate(16,3);
    // Count each source corner row once per budget. Route zero is identity.
    // Histograms include joint misses, never multiply marginal probabilities.
    L counts[5][2][18][18]={},families[5][2][2]={};
    int total=0;
    for(auto& [b,w]:bank)if(w.flags[0]&4){
        total++;
        int use[17];use[16]=selected(b);
        Plan d[16];
        for(B m=0;m<16;m++){
            d[m]=plan(moved(b,m));use[m]=selected(d[m].key);
        }
        int bad[5]={},available[5]={};
        for(int k=1;k<=4;k++){
            for(auto u:use)available[k]+=bool(u&(1<<k));
            check(available[k]>=k,"edge cover");
        }
        for(int i=0;i<N;i++){
            int ready[5]={},all=0;
            for(int m=0;m<=16;m++){
                B f=m==16?w.flags[i]:(*d[m].dest)[act[d[m].g][turns[m][i]]];
                if(!(f&2))continue;
                ++all;
                for(int k=1;k<=4;k++)ready[k]+=bool(use[m]&(1<<k));
            }
            check(all>0,"no parent route");
            for(int k=1;k<=4;k++){
                int stay=bool(use[16]&(1<<k));
                ++counts[k][stay][available[k]][ready[k]];
                bad[k]+=!ready[k];
            }
        }
        for(int k=1;k<=4;k++)++families[k][bool(use[16]&(1<<k))][bool(bad[k])];
    }
    check(total==1448,"source families");
    for(int k=1;k<=4;k++)for(int t=0;t<2;t++){
        cout<<"families "<<k<<" "<<t<<" "<<families[k][t][0]<<" "<<families[k][t][1]<<"\n";
        for(int n=k;n<=17;n++)for(int r=0;r<=n;r++)if(counts[k][t][n][r])
            cout<<"rows "<<k<<" "<<t<<" "<<n<<" "<<r<<" "<<counts[k][t][n][r]<<"\n";
    }
    unionCounts();
}
