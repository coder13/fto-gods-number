// Exact alternative generator. Two 14-bit ranks replace centre labels.
// Matching is by small radix buckets, then a direct local table.
#define PRODUCT_LIBRARY
#include "family_wave_product.cpp"
using Half=array<B,12>;
using Pair=array<uint16_t,2>;
static constexpr int P=15400;
static vector<Half> shapes;
static array<array<array<uint16_t, P>,2>,16> nextRank;
static array<Half,2> slot;
static U code(Half a){
    B seen[44]{},n=0;U v=0;
    for(auto x:a){
        if(!seen[x])seen[x]=++n;
        v=4*v+(seen[x]-1);
    }
    return v;
}
static void patterns(Half x,int i,int n,array<B,4> freq){
    if(i==12){shapes.push_back(x);return;}
    for(int k=0;k<min(4,n+1);k++)if(freq[k]<3){
        x[i]=k;freq[k]++;patterns(x,i+1,max(n,k+1),freq);freq[k]--;
    }
}
static void tables(){
    patterns({},0,0,{});
    check(shapes.size()==P,"rank count");
    vector<uint16_t> rank(1u<<24,65535);
    for(int i=0;i<P;i++)rank[code(shapes[i])]=i;
    int size[2]={};
    for(int j=36;j<60;j++){
        int v=solved[j]-36;
        int a=(v==3||v==4||v>=6);
        check(size[a]<12,"palette");slot[a][size[a]++]=j;
    }
    for(int a=0;a<2;a++)for(int m=0;m<16;m++){
        Half link;
        for(int j=0;j<12;j++){
            auto& z=slot[a];
            auto k=find(z.begin(),z.end(),turn[m][z[j]])-z.begin();
            check(k<12,"mixed sides");link[j]=k;
        }
        for(int i=0;i<P;i++){
            Half v;for(int j=0;j<12;j++)v[j]=shapes[i][link[j]];
            auto k=rank[code(v)];check(k<P,"rank");nextRank[m][a][i]=k;
        }
    }
    for(int a=0;a<2;a++)for(int m=0;m<16;m++)for(int i=0;i<P;i++)
        check(nextRank[m^8][a][nextRank[m][a][i]]==i,"inverse");
}
static Pair rankOf(const State& input){
    Pair out;
    for(int a=0;a<2;a++){
        Half x;for(int j=0;j<12;j++)x[j]=input[slot[a][j]];
        U v=code(x);int j=0;
        while(j<P&&code(shapes[j])!=v)j++;
        check(j<P,"input palette");out[a]=j;
    }
    return out;
}
static Pair applyPair(Pair x,int m){return {nextRank[m][0][x[0]],nextRank[m][1][x[1]]};}
static constexpr int BITS=16,WIDTH=1<<BITS;
struct Record {U path;uint16_t key;};
struct Side {
    vector<vector<Record>> bins;
    size_t count=0;
    Side():bins(1<<(28-BITS)){}
    template<bool reverse,bool shorter>
    void collect(Pair x,int last,U path,int d,int limit){
        if(shorter||d==limit){
            U v=U(x[0])*P+x[1];
            bins[v>>BITS].push_back({path|(U(d)<<28),uint16_t(v&(WIDTH-1))});count++;
        }
        if(d==limit)return;
        for(int m=0;m<16;m++)if(last<0||(reverse?allowTurn[m][last]:allowTurn[last][m])){
            collect<reverse,shorter>(applyPair(x,reverse?m^8:m),m,
                reverse?16*path+m:path|(U(m)<<(4*d)),d+1,limit);
        }
    }
};
static vector<string> match(const State& x,const State& y,const string& first,bool finishes,
                            const Side* reuse=nullptr){
    Side a,local;
    const Side& b=reuse?*reuse:local;
    auto p=rankOf(x);
    for(auto m:first)p=applyPair(p,hexDigit(m));
    if(finishes){
        a.collect<false,true>(p,-1,0,0,4);local.collect<true,true>(rankOf(y),-1,0,0,5);
        check(a.count==37665&&b.count==486945,"suffix masses");
    }else{
        a.collect<false,false>(p,hexDigit(first.back()),0,0,6);
        if(!reuse)local.collect<true,false>(rankOf(y),-1,0,0,6);
        check(b.count==5808384,"setup mass");
    }
    vector<U> head(WIDTH),link;vector<string> out;
    for(size_t k=0;k<a.bins.size();k++){
        auto& l=a.bins[k];auto& r=b.bins[k];
        if(l.empty()||r.empty())continue;
        link.resize(r.size());
        for(U j=0;j<r.size();j++){
            auto& h=head[r[j].key];link[j]=h;h=j+1;
        }
        for(auto [u,key]:l)for(U i=head[key];i;i=link[i-1]){
            U v=r[i-1].path;int n=u>>28,d=v>>28;
            if(finishes&&n&&d!=5)continue;
            if(n&&d&&!allowTurn[(u>>(4*(n-1)))&15][v&15])continue;
            out.push_back(first+word(u,n)+word(v,d));
        }
        for(auto& z:r)head[z.key]=0;
    }
    return out;
}
#ifndef WAVE_STREAM
int main(int argc,char** argv)try{
    check(argc==3,"inputs output");setup();auto t=Clock::now();tables();
    cout<<"rank_ms "<<ms(t)<<endl;
    auto queries=names::inputs(argv[1]);ofstream out(argv[2]);
    for(int i=0;i<int(queries.size());i++){
        auto& q=queries[i];check(q.prefix.size()==14&&q.radius==9,"budget");
        t=Clock::now();auto tails=match(q.mid,solved,"",true);
        double a=ms(t);auto prefixes=match(q.root,q.mid,q.prefix.substr(0,2),false);
        cout<<"row "<<i<<" prefixes "<<prefixes.size()<<" tails "<<tails.size()<<" paths "
            <<L(prefixes.size())*tails.size()<<" tails_ms "<<a<<" setup_ms "<<ms(t)-a<<endl;
        out<<i<<" "<<prefixes.size()<<" "<<tails.size()<<"\n";
        for(auto& s:prefixes)out<<s<<"\n";
        for(auto& s:tails)out<<(s.empty()?"-":s)<<"\n";
    }
    out.close();check(bool(out),"write");return 0;
}catch(exception& e){cerr<<e.what()<<endl;return 1;}
#endif
