// Exact fixed-edge saturation under unrestricted B then A runs.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <iostream>
#include <map>
#include <vector>
#include <unordered_map>
using namespace std;
using P=array<unsigned char,60>;
using C=array<unsigned char,24>;
using Palette=array<unsigned char,12>;
struct Hash {
    size_t operator()(const C& x)const{
        size_t k=0;
        for(int i=0;i<24;i+=4)k=k*31+x[i];
        return k;
    }
};
struct Source{int id;P x;vector<int> via;};
struct Key{int id,via;Palette a;C c;bool operator<(const Key &r)const{
    return a!=r.a?a<r.a:c<r.c;
}};
template<class T>void readin(T& x){cin.read((char*)&x,sizeof x);assert(cin);}
int main(int argc,char**){
    auto start=chrono::steady_clock::now();
    Palette a,b;readin(a);readin(b);
    vector<P> B(11520),A(11520);
    for(auto &x:B)readin(x);
    for(auto &x:A)readin(x);
    map<Palette,vector<Source>> buckets;
    vector<P> original(423);
    for(int i=0;i<423;i++){
        Source s;s.id=i;readin(s.x);original[i]=s.x;
        Palette best;best.fill(255);
        for(int j=0;j<11520;j++){
            Palette q;
            for(int k=0;k<12;k++)q[k]=s.x[A[j][b[k]]];
            if(q<best){best=q;s.via.clear();}
            if(q==best)s.via.push_back(j);
        }
        buckets[best].push_back(std::move(s));
    }
    array<unsigned char,11520> da;
    readin(da);
    vector<array<unsigned char,11520>> db(423);
    for(auto &v:db)readin(v);
    P finalT;readin(finalT);
    using Mask=unsigned __int128;
    struct Entry{int idx;Mask bits;};
    vector<Entry> ball[11];
    unordered_map<C,int,Hash> rank;
    long long arrivals[11]={},loss[81]={},ballSize[11][81]={},visited=0;
    for(int j=0;j<11520;j++){
        C key;copy_n(A[j].begin(),24,key.begin());
        assert(rank.emplace(key,j).second);
        array<unsigned char,81> distance;readin(distance);
        Mask bits=0;
        for(int r=0;r<=10;r++){
            for(int t=0;t<81;t++){
                if(distance[t]==r)bits|=Mask(1)<<t;
                ballSize[r][t]+=distance[t]<=r;
            }
            if(bits)ball[r].push_back({j,bits});
        }
    }
    assert(cin.peek()==EOF);
    vector<Mask> seen(11520);
    vector<int> used;
    vector<int> affordable[11];
    int ahist[12]={};
    for(int i=0;i<11520;i++){
        ahist[da[i]]++;
        for(int d=da[i];d<=10;d++)affordable[d].push_back(i);
    }
    long long volume[11]={},raw[11]={},shorter=0,expanded=0;
    P inverse[11520];
    for(int i=0;i<11520;i++)for(int j=0;j<60;j++)inverse[i][A[i][j]]=j;
    // Canonical target is x B[c] A[via]. Full A action on corners
    // is faithful, so relative corner permutations index exact outputs.
    struct Offer {C key;int price,tail;P physical;};
    vector<Offer> offers;
    long long distinct=0,singles=0;
    map<int,int> multiplicities;bool control=false;
    using Pattern=vector<pair<int,int>>;
    map<Pattern,int> patterns;
    int shared=0;
    Pattern group;
    for(auto &kv:buckets){
        vector<Key> keys;
        for(auto &s:kv.second)for(auto &t:B){
            Key key;key.id=s.id*11520+int(&t-B.data());
            for(int i=0;i<12;i++)key.a[i]=s.x[t[a[i]]];
            key.c.fill(255);
            for(int j:s.via){
                C c;for(int i=0;i<24;i++)c[i]=s.x[t[A[j][i]]];
                if(c<key.c){key.c=c;key.via=j;}
            }
            keys.push_back(key);
        }
        sort(keys.begin(),keys.end());
        for(size_t i=0,j;i<keys.size();i=j){
            for(j=i+1;j<keys.size()&&!(keys[i]<keys[j]);j++){}
            if(!control && j-i>1 && i>0){
                cerr<<keys[i].id<<" "<<keys[i+1].id<<" "<<keys[i-1].id<<"\n";
                control=true;
            }
            offers.clear();group.clear();
            for(size_t r=i;r<j;r++){
                int id=keys[r].id,d=db[id/11520][id%11520];
                if(d>10)continue;
                arrivals[10-d]++;
                if(j>i+1)group.emplace_back(d,keys[r].via);
                for(int l=0;l+d<=10;l++)raw[l+d]+=ahist[l];
                if(j==i+1){
                    for(int l=0;l+d<=10;l++){
                        volume[l+d]+=ahist[l];if(l<=6)shorter+=ahist[l];
                    }
                }else for(int f:affordable[10-d]){
                    Offer o;
                    for(int a=0;a<24;a++)o.key[a]=inverse[keys[r].via][A[f][a]];
                    o.price=d+da[f];o.tail=da[f];
                    for(int j=0;j<60;j++)o.physical[j]=original[id/11520][B[id%11520][A[f][finalT[j]]]];
                    offers.push_back(o);
                }
            }
            if(group.size()>1){
                // Shift all A-core coordinates on the left by one
                // common transporter. This leaves each final trit fixed.
                auto &anchor=A[argc>1?0:min_element(group.begin(),group.end())->second];
                for(auto &entry:group){
                    C key;
                    for(int m=0;m<24;m++)key[m]=anchor[inverse[entry.second][m]];
                    entry.second=rank.at(key);
                }
                sort(group.begin(),group.end());
                patterns[group]++;shared++;
            }
            expanded+=offers.size();
            // Compare equality partitions in both directions on all
            // potentially colliding rows, including the final A trit.
            if(!offers.empty()){
                auto full=offers;
                sort(full.begin(),full.end(),[](auto &x,auto &y){return x.physical<y.physical;});
                for(size_t m=1;m<full.size();m++)if(full[m].physical==full[m-1].physical)
                    assert(full[m].key==full[m-1].key);
            }
            sort(offers.begin(),offers.end(),[](auto &x,auto &y){return x.key<y.key;});
            for(size_t u=0,v;u<offers.size();u=v){
                int price=offers[u].price,tail=offers[u].tail;
                for(v=u+1;v<offers.size()&&offers[u].key==offers[v].key;v++){
                    assert(offers[v].physical==offers[u].physical);
                    price=min(price,offers[v].price);tail=min(tail,offers[v].tail);
                }
                volume[price]++;shorter+=tail<=6;
            }
            multiplicities[j-i]++;distinct++;singles+=j-i==1;
        }
    }
    for(const auto &kv:patterns){
        for(auto [d,offset]:kv.first)for(auto offer:ball[10-d]){
            C key;
            for(int m=0;m<24;m++)key[m]=A[offset][A[offer.idx][m]];
            int z=rank.at(key);
            if(!seen[z])used.push_back(z);
            auto duplicate=seen[z]&offer.bits;
            seen[z]|=offer.bits;
            while(duplicate){
                auto lo=uint64_t(duplicate);
                int bit=lo?__builtin_ctzll(lo):64+__builtin_ctzll(uint64_t(duplicate>>64));
                loss[bit]+=kv.second;duplicate&=duplicate-1;
            }
            visited++;
        }
        for(int z:used)seen[z]=0;
        used.clear();
    }
    cout<<"patterns "<<patterns.size()<<" shared "<<shared<<"\n";
    cout<<"B palettes "<<buckets.size()<<" distinct "<<distinct<<" single "<<singles<<" states "<<distinct*11520<<" seconds "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"\n";
    for(int i=0;i<=10;i++)cout<<"layer "<<i<<" "<<raw[i]<<" "<<volume[i]<<"\n";
    cout<<"restricted "<<shorter<<" expanded "<<expanded<<"\n";
    for(int t=0;t<81;t++){
        long long n=0;
        for(int r=0;r<=10;r++)n+=arrivals[r]*ballSize[r][t];
        cout<<"trit "<<t<<" "<<n<<" "<<loss[t]<<"\n";
    }
    cout<<"visited "<<visited<<"\n";
    for(auto [m,f]:multiplicities)cout<<m<<" "<<f<<"\n";
}
