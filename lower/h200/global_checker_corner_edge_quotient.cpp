// Bounded exact corner+edge Schreier ball modulo goal-preserving symmetries.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <unordered_map>
#include <unordered_set>
#include <vector>
#include <stdexcept>
using namespace std;
constexpr int C=11520,G=576,M=16;
using E=array<uint8_t,12>;
using Key=uint64_t;
uint16_t cm[C][M],cs[C][G];
E ep[G+M],ec[G+M];
template<class T> void input(T& a){cin.read((char*)&a,sizeof(a));if(!cin)throw runtime_error("input");}
uint64_t edge_image(uint64_t x,int g){
    uint64_t out=0;
    for(int i=0;i<12;i++)out|=uint64_t(ec[g][(x>>(4*ep[g][i]))&15])<<(4*i);
    return out;
}
vector<int> ties[C];
int rep[C];
Key canon(int c,uint64_t e){
    uint64_t best=(uint64_t(1)<<48)-1;
    for(int g:ties[c])best=min(best,edge_image(e,g));
    return (uint64_t(rep[c])<<48)|best;
}
bool within_extension(int c,uint64_t e,int last,int left,const unordered_set<Key>& seen) {
    if(seen.count(canon(c,e)))return true;
    if(!left)return false;
    for(int m=0;m<M;m++)if(last<0 || m%8!=last%8)
        if(within_extension(cm[c][m],edge_image(e,G+m),m,left-1,seen))return true;
    return false;
}
int main(int argc,char**argv){
    if(argc!=2)return 2;
    int maxDepth=stoi(argv[1]);
    input(cm);input(cs);input(ep);input(ec);
    uint16_t gc[12];uint64_t ge[12];input(gc);input(ge);
    uint32_t nq;input(nq);
    vector<uint16_t> qc(nq);vector<uint64_t> qe(nq);
    if(nq){cin.read((char*)qc.data(),2*nq);cin.read((char*)qe.data(),8*nq);}
    if(!cin)throw runtime_error("queries");
    for(int c=0;c<C;c++){
        rep[c]=*min_element(cs[c],cs[c]+G);
        for(int g=0;g<G;g++)if(cs[c][g]==rep[c])ties[c].push_back(g);
    }
    unordered_set<Key> seen;
    vector<Key> layer;
    for(int i=0;i<12;i++){
        Key k=canon(gc[i],ge[i]);if(seen.insert(k).second)layer.push_back(k);
    }
    auto mass=[](Key k) {
        int c=k>>48;uint64_t e=k&((uint64_t(1)<<48)-1);
        int fixed=0;
        for(int g:ties[c])if(edge_image(e,g)==e)fixed++;
        if(!fixed || G%fixed)throw runtime_error("stabilizer");
        return G/fixed;
    };
    uint64_t total=0;
    vector<Key> queries;vector<int> answers(nq,-1);
    for(size_t i=0;i<nq;i++)queries.push_back(canon(qc[i],qe[i]));
    for(int d=0;d<=maxDepth;d++){
        for(size_t i=0;i<nq;i++)if(answers[i]<0 && seen.count(queries[i]))answers[i]=d;
        uint64_t m=0;for(Key k:layer)m+=mass(k);
        total+=m;
        cout<<"{\"depth\":"<<d<<",\"orbits\":"<<layer.size()<<",\"mass\":"<<m
            <<",\"cumulative_mass\":"<<total<<"}"<<endl;
        if(d==maxDepth)break;
        vector<Key> next;
        for(Key k:layer){
            int c=k>>48;uint64_t e=k&((uint64_t(1)<<48)-1);
            for(int m=0;m<M;m++){
                Key n=canon(cm[c][m],edge_image(e,G+m));
                if(seen.insert(n).second)next.push_back(n);
                if(seen.size()>22000000){
                    cout<<"{\"resource_limit\":true,\"complete_depth\":"<<d<<"}"<<endl;
                    return 0;
                }
            }
        }
        layer.swap(next);
    }
    cout<<"{\"query_distances\":[";
    for(size_t i=0;i<nq;i++){if(i)cout<<",";cout<<answers[i];}
    cout<<"],\"within12\":[";
    if(maxDepth==8) {
        for(size_t j=0;j<min(size_t(nq),size_t(272));j++) {
            size_t i=j<128?j:j+1024; // roots, then planted states and images
            if(i>=nq)break;
            if(j)cout<<",";
            cout<<(within_extension(qc[i],qe[i],-1,4,seen)?"true":"false");
        }
    }
    cout<<"]}"<<endl;
}
