// Direct comparison. Run the earlier full enumeration on every row.
// The control also writes out the specific corners requested by the filter.
#define FAMILY_WAVE_OBSERVE
#define main full_palette_main
#include "family_wave_free.cpp"
#undef main
namespace {
vector<int> lanes;
vector<vector<L>> masks;
void observe(int name,U rank,const Bits& x,const Bits& y){
    U id=name*R+rank;
    for(U i=0;i<lanes.size();i++){
        U k=lanes[i];
        if(((x[k>>6]|y[k>>6])>>(k&63))&1)
            masks[i][id>>6]|=1ULL<<(id&63);
    }
}
}
int main(int argc,char** argv)try{
    require(argc==9);
    ifstream q(argv[5]);int k;
    while(q>>k){require(k>=0&&k<C);lanes.push_back(k);}
    require(q.eof()&&!lanes.empty()&&lanes.size()<=256);
    static_assert(R%64==0); // no bitmap word shared by two workers
    masks.assign(lanes.size(),vector<L>(24*R/64));
    char count[]="24";argv[5]=count;
    if(full_palette_main(argc,argv)!=0)return 1;
    ofstream out(string(argv[4])+".bits",ios::binary);
    for(auto& m:masks)out.write((const char*)m.data(),8*m.size());
    require(out.flush().good());
    return 0;
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
