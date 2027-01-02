// Average pair collisions of the frozen edge maps over uniform even edges.
// Count conjugators by cycle type, without enumerating any new edge states.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>
using namespace std;
using P=array<uint8_t,12>; using L=uint64_t;
P inverse(P p){P q;for(int i=0;i<12;i++)q[p[i]]=i;return q;}
struct Cycles{
    array<array<uint8_t,12>,12> v{};
    array<int,13> count{};
    L signature=0,centralizer=1;
    bool split=true;
    Cycles(P p){
        bool seen[12]={};int n=0;
        for(int i=0;i<12;i++)if(!seen[i]){
            int j=i,k=0;
            do{seen[j]=true;v[n][k++]=j;j=p[j];}while(j!=i);
            count[k]++;n++;
        }
        for(int k=1;k<=12;k++){
            signature|=L(count[k])<<(4*(k-1));
            if(count[k]&&(!(k&1)||count[k]>1))split=false;
            for(int j=1;j<=count[k];j++)centralizer*=L(k)*j;
        }
    }
};
L conjugators(P a,P b){
    Cycles x(a),y(b);
    if(x.signature!=y.signature)return 0;
    if(!x.split)return x.centralizer/2;
    // Distinct odd cycle lengths: all conjugators have the same parity.
    P q{};int n=0;
    // For a split partition, match its unique cycles by length.
    auto lengths=[](P p){
        array<int,12> lengths{};bool seen[12]={};int n=0;
        for(int i=0;i<12;i++)if(!seen[i]){
            int j=i,k=0;do{seen[j]=true;k++;j=p[j];}while(j!=i);
            lengths[n++]=k;
        }
        return lengths;
    };
    auto lx=lengths(a),ly=lengths(b);
    for(int i=0;i<12&&lx[i];i++)for(int j=0;j<12&&ly[j];j++)if(lx[i]==ly[j]){
        for(int k=0;k<lx[i];k++)q[y.v[j][k]]=x.v[i][k];
        n++;break;
    }
    if(!n)throw runtime_error("empty conjugator");
    int parity=0;for(int i=0;i<12;i++)for(int j=0;j<i;j++)parity^=q[j]>q[i];
    return parity?0:x.centralizer;
}
int main(int argc,char**argv)try{
    if(argc!=2&&argc!=3)throw runtime_error("maps.bin [--check]");
    ifstream f(argv[1],ios::binary);if(!f)throw runtime_error("open");
    vector<P> p,c,pi,ci;P a,b;
    while(f.read((char*)a.data(),12)){
        if(!f.read((char*)b.data(),12))throw runtime_error("truncated");
        p.push_back(a);c.push_back(b);pi.push_back(inverse(a));ci.push_back(inverse(b));
    }
    if(!f.eof()||p.size()!=4608)throw runtime_error("dimensions");
    auto pair_count=[&](size_t i,size_t j){
        P left,right;
        // c_j^-1 c_i x = x p_j p_i^-1
        for(int k=0;k<12;k++){left[k]=ci[j][c[i][k]];right[k]=p[j][pi[i][k]];}
        return conjugators(left,right);
    };
    if(argc==3){
        if(string(argv[2])!="--check")throw runtime_error("unknown option");
        for(L k=0;k<1024;k++){
            size_t i=(k*2654435761ULL+17)%p.size(),j=(k*11400714819323198485ULL+91)%p.size();
            if(i!=j)cout<<i<<" "<<j<<" "<<pair_count(i,j)<<"\n";
        }
        return 0;
    }
    L sum=0,possible=0,pairs=0;
    for(size_t i=0;i<p.size();i++)for(size_t j=0;j<i;j++){
        L n=pair_count(i,j);sum+=n;possible+=n!=0;pairs++;
    }
    cout<<"{\"maps\":"<<p.size()<<",\"map_pairs\":"<<pairs
        <<",\"pairs_with_some_even_collision\":"<<possible
        <<",\"sum_even_conjugators\":"<<sum<<",\"even_edges\":239500800"
        <<",\"expected_colliding_pairs\":"<<double(sum)/239500800.0<<"}\n";
}catch(const exception& e){cerr<<e.what()<<"\n";return 1;}
