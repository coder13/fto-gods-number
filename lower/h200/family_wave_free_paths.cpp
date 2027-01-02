// Save the two lists of path factors, never the product.
#define FAMILY_WAVE_MANY_LIBRARY
#include "family_wave_many.cpp"
int main(int argc,char** argv)try{
    using namespace many;
    check(argc>=5,"model panel prefix group...");
    threads=2;init(argv[1],argv[2],1);build();
    cerr<<"setup "<<seconds()<<endl;
    for(int j=4;j<argc;j++){
        U f=stoul(argv[j]);check(f<N,"edge");
        string base=string(argv[3])+argv[j];
        ofstream ls(base+".left",ios::binary),rs(base+".right",ios::binary);
        double begin=seconds();
        L na=0,nb=0;
        for(auto& a:back(f,targets[0].body))pathsFor(a.e,2,[&](const Part& t){
            for(auto& x:ball[t.e]){
                L token=t.token(x);
                ls.write((char*)&token,8);ls.write((char*)&a.g,2);ls.write((char*)&a.h,2);
                na++;
            }
        });
        pathsFor(f,5,[&](const Part& t){
            for(auto& x:ball[t.e]){
                L token=t.token(x);rs.write((char*)&token,8);nb++;
            }
        });
        check(ls.flush().good()&&rs.flush().good(),"factors");
        cerr<<"group "<<f<<" left "<<na<<" right "<<nb<<" elapsed "<<seconds()-begin<<endl;
    }
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
