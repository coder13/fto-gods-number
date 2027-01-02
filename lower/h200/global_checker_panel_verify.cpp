// Audit the exported index in physical coordinates. The only group data
// supplied are the full 576 site/colour maps. No coupling or subgroup tables.
#include <algorithm>
#include <array>
#include <fstream>
#include <iostream>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
using Byte=unsigned char;
template<size_t N> using Row=array<Byte,N>;
using State=Row<60>;
using Base=Row<36>;
using Centres=Row<24>;
struct Map { State p,c; };

void need(bool ok,const char* why){
    if(!ok)throw runtime_error(why);
}
template<size_t N> Row<N> decode(const string& s){
    need(s.size()==N*2,"bad row");
    Row<N> r;
    for(size_t i=0;i<N;i++)r[i]=Byte(stoul(s.substr(2*i,2),nullptr,16));
    return r;
}
template<size_t N> Row<N> readRow(){
    Row<N> r;
    cin.read(reinterpret_cast<char*>(r.data()),N);
    need(bool(cin),"truncated input");
    return r;
}
template<size_t N> Row<N> slice(const Map& m,const Row<N>& s, int start){
    Row<N> a;
    for(size_t i=0;i<N;i++)a[i]=m.c.at(s.at(int(m.p.at(i+start))-start));
    return a;
}

int main(int argc,char** argv)try{
    need(argc==2,"export directory");
    array<Map,576> group;
    for(auto& m:group){m.p=readRow<60>();m.c=readRow<60>();}
    set<Row<36>> ledger;
    for(int i=0;i<11884;i++)ledger.insert(readRow<36>());
    need(ledger.size()==11884,"ledger size");
    set<Base> keys;
    unsigned long long states=0,rotations=0,missing=0;
    for(int job=0;job<24;job++){
        string name=string(argv[1])+"/"+to_string(job);
        ifstream bases(name+".bases"),data(name+".rows"),bits(name+".evidence",ios::binary);
        need(bases&&data&&bits,"package input");
        vector<pair<int,Centres>> rows;
        int h,t,g;
        string a,b;
        while(data>>h>>t>>a)rows.emplace_back(h,decode<24>(a));
        need(!rows.empty()&&data.eof(),"invalid columns");
        while(bases>>a>>b>>g){
            auto x=decode<36>(a);
            auto d=decode<24>(b);
            need(keys.insert(x).second,"duplicate edge/corner pair");
            Row<12> edge;
            copy_n(x.begin()+24,12,edge.begin());
            Row<24> corners;
            copy_n(x.begin(),24,corners.begin());
            vector<Map> sameEdge,samePair;
            for(auto& m:group){
                auto e=slice(m,edge,24);
                need(e>=edge,"edge is not minimal");
                if(e!=edge)continue;
                sameEdge.push_back(m);
                auto y=slice(m,corners,0);
                need(y>=corners,"corner is not minimal");
                if(y==corners)samePair.push_back(m);
            }
            need(samePair.size()>=4,"low symmetry base");
            set<Centres> canonical;
            set<Centres> known;
            for(auto& key:ledger)if(equal(edge.begin(),edge.end(),key.begin())){
                Centres r;
                copy_n(key.begin()+12,24,r.begin());
                for(auto& m:sameEdge)known.insert(slice(m,r,36));
            }
            for(auto& entry:rows){
                auto orig=slice(group.at(g),entry.second,36);
                Centres z;
                for(int i=0;i<24;i++)z[i]=orig.at(d[i]);
                int k=0;
                Centres best=z;
                for(auto& m:samePair){
                    auto r=slice(m,z,36);
                    k+=r==z;
                    best=min(best,r);
                }
                need(k==entry.first&&k>=4&&48%k==0,"bad stabilizer");
                need(canonical.insert(best).second,"duplicate orbit");
                int flag=bits.get();
                need(flag>=0&&flag<64&&int(known.count(z))==(flag&1),"ledger mismatch");
                states++;rotations+=48/k;missing+=!flag;
            }
        }
        need(bases.eof()&&bits.peek()==EOF,"input length");
    }
    need(keys.size()==1690&&states==3186388&&rotations==38096352,"mass");
    cout<<keys.size()<<" "<<states<<" "<<rotations<<" "<<missing<<"\n";
}catch(const exception& e){cerr<<e.what()<<"\n";return 1;}
