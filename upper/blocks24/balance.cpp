// Exact (A,B) turn-count signatures with no repeated adjacent axis.
// Bit 4*a+k encodes the existence of a length d walk with a turns on
// checkerboard A, d-a on B, and first turn about axis k.
#include "pair.hpp"
#include <iomanip>
#include <sys/resource.h>
using Hist=array<L,5>;
constexpr U ones=0x11111111u;
static inline U allowed(U x,int blocked){
    x&=~(ones<<blocked);
    x|=x>>2;
    return (x|(x>>1))&ones;
}
int main(){
    seconds();
    PairTable t(cin);
    check(cin.peek()==EOF);
    vector<U> cur(t.rows()),next(t.rows());
    // At d=0 the empty route is compatible with every first move.
    for(int g=0;g<NS;g++){
        int e=t.eg[g][t.E.start()];
        if(e==t.repr[t.orbit[e]])cur[t.orbit[e]*NA+t.ag[g][t.A.start()]]=15;
    }
    cout<<fixed<<setprecision(6)<<"setup "<<t.rows()<<" "<<seconds()<<endl;
    for(int d=0;d<=12;d++){
        if(d){
            fill(next.begin(),next.end(),0);
            for(int i=0;i<(int)t.repr.size();i++){
                auto out=next.data()+i*NA;
                for(int m=0;m<16;m++){
                    int e=t.em[m][t.repr[i]],g=t.toRep[e],ban=t.axis[g][m];
                    int shift=4*isA[m%8]+axisOf[m%8];
                    auto &a1=t.am[m],&a2=t.ag[g];
                    const U *p=cur.data()+t.orbit[e]*NA;
                    for(int a=0;a<NA;a++)
                        out[a]|=allowed(p[a2[a1[a]]],ban)<<shift;
                }
            }
            cur.swap(next);
        }
        // Up to seven A turns fit. Larger values cannot feed a smaller a.
        for(int a=max(0,d-7);a<=min(7,d);a++){
            Hist h{};
            for(int i=0;i<(int)t.repr.size();i++){
                auto p=cur.data()+i*NA;
                for(int j=0;j<NA;j++){
                    U flags=(p[j]>>(4*a))&15;
                    h[__builtin_popcount(flags)]+=t.weight[i];
                }
            }
            L total=0;
            cout<<"axes "<<a<<" "<<d-a;
            for(auto n:h){cout<<" "<<n;total+=n;}
            check(total==L(NE)*NA);
            cout<<"\n";
        }
        cout<<"time "<<d<<" "<<seconds()<<endl;
    }
    rusage r{};
    check(getrusage(RUSAGE_SELF,&r)==0);
#ifdef __APPLE__
    cout<<"peak "<<r.ru_maxrss<<endl;
#else
    cout<<"peak "<<r.ru_maxrss*1024LL<<endl;
#endif
}
