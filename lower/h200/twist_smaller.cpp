// Profile adaptive edge orientation using the 416888-edge transition graph.
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wreturn-type"
#define main old_main
#include "twist_middle.cpp"
#undef main
#pragma GCC diagnostic pop
vector<int> stabilizer;
// Fixed normal words under each nontrivial solved-state rotation/reflection.
// Runs are single turns or opposite-face pairs in increasing face order.
L extra(int d){
    L result=0;
    for(auto& g:G){
        int fixed=0;
        for(int i=0;i<16;i++)fixed+=g.turn[i]==i;
        if(fixed==16)continue;
        L dp[12][5]{};
        dp[0][4]=1;
        for(int i=0;i<d;i++)for(int m=0;m<16;m++){
            int f=m%8,a=axis[f];
            L n=accumulate(dp[i],dp[i]+5,L(0))-dp[i][a];
            if(g.turn[m]==m)dp[i+1][a]+=n;
            if(i+2>d||f>opposite[f])continue;
            for(int b=opposite[f];b<16;b+=8){
                int x=g.turn[m],y=g.turn[b];
                if((x==m&&y==b)||(x==b&&y==m))dp[i+2][a]+=n;
            }
        }
        result+=accumulate(dp[d],dp[d]+5,L(0));
    }
    return result;
}
void analyze(int d,const vector<Values>& t){
    L total=0,old=0,adaptive=0,loops=0,trivial=0;
    for(int i=0;i<int(t.size());i++){
        L n=t[i][4];
        total+=n;
        if(!n)continue;
        for(auto [j,g]:trans[i]){
            L k=t[j][4];
            if(!k)continue;
            old+=n*(i<=j);
            if(i==j)loops+=n;
            if(make_pair(n*stabilizer[i],i)<=make_pair(k*stabilizer[j],j)){
                adaptive+=n;
                if(stabilizer[i]==1&&stabilizer[j]==1)trivial+=n;
            }
        }
    }
    L corr=extra(d);
    if((total+corr)%48)abort();
    cout<<d<<' '<<total<<' '<<corr<<' '<<(total+corr)/48<<' '<<old/48<<' '<<adaptive/48<<' '<<loops/48<<' '<<trivial/48<<' '<<(adaptive+16*corr)/48<<endl;
}
int main(){
    for(auto& g:G){
        for(auto& a:g.pos)cin>>a;
        for(auto& t:g.label)for(auto& a:t)cin>>a;
        for(auto& a:g.turn)cin>>a;
    }
    for(auto& r:moves)for(auto& a:r)cin>>a;
    for(auto& a:opposite)cin>>a;
    for(auto& a:axis)cin>>a;
    for(auto& a:keep)cin>>a;
    string s;int h;
    indexof.reserve(500000);
    while(cin>>s>>h){
        Row e;
        for(int i=0;i<12;i++)e[i]=int(string("0123456789ab").find(s.at(i)));
        add(e,h);
        stabilizer.push_back(h);
    }
    if(reps.size()!=416888||code(reps[0])!=0x123456789abULL)abort();
    build();
    for(int i=0;i<int(reps.size());i++)for(auto [j,g]:trans[i]){
        int a=0,b=0;
        for(auto t:trans[i])a+=t.to==j;
        for(auto t:trans[j])b+=t.to==i;
        if(a*stabilizer[j]!=b*stabilizer[i])abort();
    }
    vector<Values> tab[3];
    for(auto& v:tab)v.resize(reps.size());
    tab[0][0][4]=1;
    for(int d=0;d<=11;d++){
        auto &src=tab[d%3],&single=tab[(d+1)%3],&dbl=tab[(d+2)%3];
        if(d)for(auto& r:src)r[4]=r[0]+r[1]+r[2]+r[3];
        analyze(d,src);
        if(d==11)break;
        for(int i=0;i<int(src.size());i++){
            auto &r=src[i]; if(!r[4])continue;
            for(int m=0;m<16;m++){
                int f=m%8;
                L n=r[4]-r[axis[f]];
                auto [j,g]=trans[i][m];
                auto &t=G[g].turn;
                single[j][axis[t[m]%8]]+=n;
                if(f>opposite[f])continue;
                for(int b=opposite[f];b<16;b+=8){
                    auto [k,h]=trans[j][t[b]];
                    dbl[k][axis[G[h].turn[t[b]]%8]]+=n;
                }
            }
        }
        fill(src.begin(),src.end(),Values{});
    }
}
