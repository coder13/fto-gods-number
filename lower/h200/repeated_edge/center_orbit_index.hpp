#pragma once
// Host-side exact colour-orbit index. Include after Input, Prepared and otherSite.
#include <array>
#include <cstdint>
#include <queue>
#include <set>
#include <unordered_map>
#include <vector>
struct OrbitIndex {
    static constexpr unsigned size = 1u << 24;
    vector<uint16_t> labels, transport;
    unordered_map<Word,unsigned> ids;
    array<unsigned,11520> inverse;
    vector<vector<unsigned>> stabilizers;
    static Word encode(const array<int,12>& p){Word k=0;for(int x:p)k=(k<<4)|x;return k;}
    unsigned compose(unsigned x,unsigned y) const {
        array<int,12> p;
        for(int j=0;j<12;j++)p[j]=perms[x][perms[y][j]];
        auto it=ids.find(encode(p));need(it!=ids.end());return it->second;
    }
    array<array<int,12>,11520> perms;
    unsigned orbits=0, patterns=0;
    OrbitIndex(const Input& d):labels(size,0),transport(size,0) {
        int siteIndex[60]; fill(siteIndex,siteIndex+60,-1);
        for(int j=0;j<12;j++)siteIndex[otherSite(j)]=j;
        for(unsigned g=0;g<11520;g++){
            bool seen[12]={};
            for(int j=0;j<12;j++){
                int k=siteIndex[d.core[g][otherSite(j)]];
                need(k>=0&&!seen[k]);seen[k]=true;perms[g][j]=k;
            }
        }
        // Verify the projected permutations form a group. Closure under a
        // generating set plus reachability of every listed element suffices.
        for(unsigned g=0;g<11520;g++)need(ids.emplace(encode(perms[g]),g).second);
        array<int,12> identity; iota(identity.begin(),identity.end(),0);
        auto id=ids.find(encode(identity));need(id!=ids.end());
        for(unsigned g=0;g<11520;g++){
            array<int,12> inv;for(int j=0;j<12;j++)inv[perms[g][j]]=j;
            auto it=ids.find(encode(inv));need(it!=ids.end());inverse[g]=it->second;
        }
        stabilizers.emplace_back(); // orbit zero is the invalid sentinel
        vector<unsigned> generators; vector<bool> reached(11520);
        for(unsigned next=0;;){
            fill(reached.begin(),reached.end(),false);
            queue<unsigned> q;q.push(id->second);reached[id->second]=true;unsigned count=0;
            while(!q.empty()){
                unsigned x=q.front();q.pop();count++;
                for(unsigned g:generators){
                    array<int,12> composed;
                    for(int j=0;j<12;j++)composed[j]=perms[x][perms[g][j]];
                    auto it=ids.find(encode(composed));need(it!=ids.end());
                    if(!reached[it->second]){reached[it->second]=true;q.push(it->second);}
                }
            }
            if(count==11520)break;
            while(next<11520&&reached[next])next++;
            need(next<11520);generators.push_back(next++);
        }
        array<int,12> a={0,0,0,1,1,1,2,2,2,3,3,3};
        do {
            unsigned code=0;
            for(int x:a)code=(code<<2)|x;
            patterns++;
            if(labels[code])continue;
            need(++orbits<65536);
            stabilizers.emplace_back();
            for(unsigned g=0;g<11520;g++){
                unsigned b=0;for(int k:perms[g])b=(b<<2)|a[k];
                if(b==code)stabilizers.back().push_back(g);
                need(labels[b]==0||labels[b]==orbits);
                if(!labels[b]){labels[b]=orbits;transport[b]=g;}
            }
        }while(next_permutation(a.begin(),a.end()));
        need(patterns==369600);
    }
};
struct BankOrbit {
    int palette[256];
    uint16_t row[4096], transporter[4096];
    BankOrbit(const Input& d, unsigned bank,const OrbitIndex& index) {
        fill(palette,palette+256,-1);
        set<int> colors;
        for(int j=0;j<12;j++)colors.insert(d.bodies[bank][0][otherSite(j)-24]);
        need(colors.size()==4);int n=0;for(int c:colors)palette[c]=n++;
        for(int r=0;r<4096;r++){
            int counts[4]={};unsigned code=0;
            for(int j=0;j<12;j++){
                int c=palette[d.bodies[bank][r][otherSite(j)-24]];
                need(c>=0);counts[c]++;code=(code<<2)|c;
            }
            for(int c:counts)need(c==3);
            row[r]=index.labels[code];transporter[r]=index.transport[code];need(row[r]!=0);
        }
    }
    unsigned code(const Input& d,const Prepared& p,unsigned bank) const {
        unsigned code=0;
        for(int j=0;j<12;j++){
            int c=palette[p.value[d.post[bank][otherSite(j)]-24]];
            if(c<0)return OrbitIndex::size;
            code=(code<<2)|c;
        }
        return code;
    }
    uint16_t label(const Input& d,const Prepared& p,unsigned bank,const OrbitIndex& index) const {
        unsigned c=code(d,p,bank);
        return c==OrbitIndex::size?0:index.labels[c];
    }
};
