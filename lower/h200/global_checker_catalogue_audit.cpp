// Exhaustive audit of the compressed edge catalogue. Input contains the 576
// physical edge actions and the native catalogue in rank order.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <unordered_map>
#include <vector>
using namespace std;
using Row=array<uint8_t,12>;
using Key=uint64_t;
struct Action {Row site,label;};
Key key(const Row& r) {
    Key k=0;
    for(auto x:r)k=(k<<4)|x;
    return k;
}
int parity(const Row& r) {
    int p=0;
    for(int i=0;i<12;i++)for(int j=0;j<i;j++)p^=r[j]>r[i];
    return p;
}
int main(){
    vector<Action> all(576);
    for(auto& a:all) {
        for(auto* r:{&a.site,&a.label}) {
            for(auto& v:*r){int x;cin>>x;if(!cin||x<0||x>=12)throw runtime_error("action");v=x;}
            Row t=*r;sort(t.begin(),t.end());
            for(int i=0;i<12;i++)if(t[i]!=i)throw runtime_error("bijection");
        }
        if(parity(a.site)!=parity(a.label))throw runtime_error("parity action");
    }
    Row identity; iota(identity.begin(),identity.end(),0);
    // Group actions with identical site permutation. Each has exactly one
    // label action sending any specified symbol to zero.
    vector<vector<int>> groups;
    for(int i=0;i<576;i++){
        size_t j=0;
        while(j<groups.size()&&all[groups[j][0]].site!=all[i].site)j++;
        if(j==groups.size())groups.emplace_back();
        groups[j].push_back(i);
    }
    if(groups.size()!=48)throw runtime_error("site groups");
    int pure=0;
    for(auto& g:groups){
        if(g.size()!=12)throw runtime_error("label fibre");
        for(int x=0;x<12;x++){
            int n=0;for(int h:g)n+=all[h].label[x]==0;
            if(n!=1)throw runtime_error("normalization");
        }
        pure+=all[g[0]].site==identity;
    }
    if(pure!=1)throw runtime_error("pure labels");
    int n;cin>>n;
    if(n!=416888)throw runtime_error("catalogue size");
    unordered_map<Key,int> ids;
    vector<int> stab(n),mass(n);
    Key previous=0;
    for(int i=0;i<n;i++){
        Row r;
        for(auto& v:r){int x;cin>>x;if(!cin||x<0||x>=12)throw runtime_error("row");v=x;}
        cin>>stab[i];
        Key k=key(r);
        Row t=r;sort(t.begin(),t.end());
        if(t!=identity||r[0]!=0||parity(r)||!stab[i]||48%stab[i]||
           (i&&k<=previous)||!ids.emplace(k,i).second)throw runtime_error("catalogue row");
        previous=k;
    }
    Row r=identity;
    uint64_t visited=0,checksum=14695981039346656037ull;
    do {
        if(parity(r))continue;
        Key best=~Key(0);
        int witness=-1;
        for(auto& g:groups){
            int p0=r[all[g[0]].site[0]];
            int h=-1;
            for(int a:g)if(all[a].label[p0]==0){h=a;break;}
            if(h<0)throw runtime_error("missing transport");
            const auto& a=all[h];
            Key k=0;
            // A prefix already exceeding best cannot improve the minimum.
            for(int j=0;j<12;j++) {
                k=(k<<4)|a.label[r[a.site[j]]];
                if(k>(best>>(4*(11-j)))){k=~Key(0);break;}
            }
            if(k<best){best=k;witness=h;}
        }
        auto it=ids.find(best);
        if(it==ids.end()||witness<0)throw runtime_error("uncovered normalized edge");
        Row transported;
        const auto& a=all[witness];
        for(int j=0;j<12;j++)transported[j]=a.label[r[a.site[j]]];
        if(key(transported)!=best)throw runtime_error("bad transport");
        mass[it->second]++;
        checksum=(checksum^uint64_t(it->second))*1099511628211ull;
        visited++;
    }while(next_permutation(r.begin()+1,r.end()));
    uint64_t raw=0;
    for(int i=0;i<n;i++){
        if(mass[i]!=48/stab[i])throw runtime_error("orbit mass");
        raw+=12ull*mass[i];
    }
    cout<<"{\"catalogue_classes\":"<<n<<",\"normalized_edges\":"<<visited
        <<",\"legal_edges\":"<<raw<<",\"rank_map_fnv64\":\""<<hex<<checksum
        <<"\",\"all_transports_checked\":true,\"all_orbit_masses_checked\":true}\n";
}
