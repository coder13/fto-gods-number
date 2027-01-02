// Exact full-row equality. Cache tied transporters by edge and turn, since
// flip fixes edges and commutes with moves. No external tables or solvers.
#include <algorithm>
#include <array>
#include <chrono>
#include <iostream>
#include <unordered_map>
#include <unordered_set>
#include <vector>
#include <stdexcept>
using namespace std;
using B=unsigned char;
using U=uint64_t;
using Row=array<B,60>;
void check(bool t){if(!t) throw runtime_error("invalid input or control");}
Row readrow(){
    Row x;
    for(auto& c:x){int i;cin>>i;check(cin&&i>=0&&i<60);c=i;}
    return x;
}
struct Group{Row p,c[12];int m;};
Group G[48];
Row moves[17],flip;
struct Hash{
    U operator()(const Row& x)const{
        U h=0;
        for(B i:x)h=31*h+i;
        return h^(h>>32);
    }
};
using Set=unordered_set<Row,Hash>;
struct Orbit{
    array<vector<unsigned short>,17> tied;
    unsigned mask=0;
};
unordered_map<U,Orbit> cache;
Orbit& lookup(const Row& x){
    U k=0;
    for(int i=24;i<36;++i)k=k*16+x[i]-24;
    auto [it,fresh]=cache.try_emplace(k);
    auto& o=it->second;
    if(fresh){
        U v[16];fill(v,v+16,~U(0));
        for(auto& a:G){
            auto& c=a.c[x[a.p[24]]-24];
            U t=0;
            for(int i:{24,26,28,29,30,31,32,33,34})t=t*16+c[x[a.p[i]]]-24;
            v[a.m]=min(v[a.m],t);
        }
        for(int i=0;i<16;i++)if(v[i]<=v[i^8])o.mask|=1u<<i;
    }
    return o;
}
Row key(const Row& x,Orbit& o,int m=16,bool flipped=false){
    auto& t=o.tied[m];
    auto& p=moves[m];
    if(t.empty()){
        U best=~U(0);
        for(int j=0;j<48;++j){
            auto& a=G[j];
            int b=x[p[a.p[24]]]-24;
            U val=0;
            for(int i=24;i<36;++i)val=val*16+a.c[b][x[p[a.p[i]]]]-24;
            if(val<best){t.clear();best=val;}
            if(val==best)t.push_back(j*12+b);
        }
    }
    Row best{};best[0]=255;
    for(int idx:t){
        auto& g=G[idx/12];
        auto& c=g.c[idx%12];
        Row y;
        for(int i=0;i<60;++i){
            int j=p[g.p[i]];
            y[i]=c[x[flipped?flip[j]:j]];
        }
        if(y<best)best=y;
    }
    return best;
}
struct Result{U n=0,hits=0;Set exc;};
Result screen(const Set& rows,size_t bits,bool ordered){
    vector<bool> bitmap(bits);
    auto slot=[&](const Row& x){return Hash{}(x)%bits;};
    for(auto& x:rows)bitmap[slot(x)]=true;
    Result r;
    for(auto& x:rows){
        auto& o=lookup(x);
        for(int m=16;m>=0;--m)if(m==16||!ordered||(o.mask&(1u<<m))){
            auto y=key(x,o,m,true);
            ++r.n;
            if(bitmap[slot(y)])r.exc.insert(y);
        }
    }
    for(auto& x:rows){
        check(bitmap[slot(x)]);
        r.hits+=r.exc.count(x);
    }
    return r;
}
void dump(const Set& s){
    for(auto& x:s)cout.write(reinterpret_cast<const char*>(x.data()),60);
}
int main(){
    int d;cin>>d;check(d>=0&&d<=7);
    Row root=readrow();flip=readrow();
    for(auto& m:moves)m=readrow();
    for(auto& g:G){
        g.p=readrow();cin>>g.m;check(g.m>=0&&g.m<16);
        for(auto& c:g.c)c=readrow();
    }
    for(int k:{1,2}){
        Set control;
        for(int i=0;i<k;++i){
            Row x=readrow();
            control.insert(key(x,lookup(x)));
        }
        check(control.size()==k);
        for(bool ordered:{false,true})check(screen(control,1,ordered).hits>0);
    }
    auto start=chrono::steady_clock::now();
    auto elapsed=[&](){return chrono::duration<double>(chrono::steady_clock::now()-start).count();};
    Set seen;
    vector<Row> front{key(root,lookup(root))};
    seen.insert(front[0]);
    cout<<"1";
    for(int j=0;j<d;++j){
        vector<Row> next;
        for(auto& x:front){
            auto& o=lookup(x);
            for(int i=0;i<16;++i){
                Row y=key(x,o,i);
                if(seen.insert(y).second)next.push_back(y);
            }
        }
        front.swap(next);
        cout<<" "<<front.size();
    }
    auto bfs=elapsed();
    auto r=screen(seen,16*seen.size(),true);
    auto ordered=elapsed()-bfs;
    check(!r.hits);
    cout<<"\n"<<seen.size()<<" "<<r.n<<" "<<r.exc.size()<<" "<<r.hits<<" "
        <<cache.size()<<" "<<bfs<<" "<<ordered<<"\n";
    if(d<=5){dump(seen);dump(r.exc);}
    // Same exact keys, independently of any orientation pruning.
    auto before=elapsed();
    auto all=screen(seen,16*seen.size(),false);
    check(all.n==17*seen.size()&&!all.hits);
    cerr<<"radius "<<d<<" unpruned "<<all.n<<" exceptions "<<all.exc.size()
        <<" hits "<<all.hits<<" seconds "<<elapsed()-before<<endl;
}
