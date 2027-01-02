#include "global_frontier.hpp"
using namespace frontier;
int main()try{
    init();Input in;Seen seen;
    ofstream o("shell10.part",ios::binary);
    vector<U> offset(N+1);
    o.write((char*)offset.data(),4*(N+1));
    Totals layer;L probes=0;
    for(U e=0;e<N;e++){
        seen.clear();
        for(int d:{8,9})in.each(d,e,[&](U x){check(seen.insert(x),"prior duplicate");});
        auto boundary=seen.touched.size();
        for(auto a:incoming[e]){
            auto& t=*sh[a.m][a.g];
            in.each(9,a.from,[&](U x){
                U v=transportKey(e,t,x);
                probes++;
                if(seen.insert(v))layer.add(e,v);
            });
        }
        U n=seen.touched.size()-boundary;
        if(n)o.write((char*)&seen.touched[boundary],4*n);
        check(o.good()&&layer.keys<=expected[10],"layer storage");
        offset[e+1]=layer.keys;
        if(!(e%65536))cerr<<e<<" "<<layer.keys<<" "<<seconds()<<endl;
    }
    check(probes==16*expected[9] && layer.keys==expected[10] &&
          layer.bodies==1928004679585ULL-152881712704ULL &&
          layer.positions==1066109400756633600ULL-84537460799815680ULL,"independent layer check");
    o.seekp(0);o.write((char*)offset.data(),4*(N+1));o.close();
    check(o.good() && rename("shell10.part","shell10")==0,"finish layer");
    cout<<"layer10 "<<layer.keys<<" "<<layer.bodies<<" "<<layer.positions<<" "<<seconds()<<endl;
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
