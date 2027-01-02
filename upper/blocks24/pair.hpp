// Retain the redundant centre rows when a canonical edge has a stabilizer.
// Its axis transporter then depends only on the raw edge, never the centre.
#pragma once
#define FTO_PAIR_TYPES_ONLY
#include "quotient.cpp"
#undef FTO_PAIR_TYPES_ONLY
#include <fstream>
#include <chrono>

using U=uint32_t;
using L=uint64_t;
constexpr int axisOf[]={0,1,2,2,3,3,1,0};
constexpr int isA[]={1,1,1,0,0,1,0,0};
#ifdef PAIR_ROTATIONS_ONLY
constexpr int NS=12;
#else
constexpr int NS=48;
#endif
inline double seconds(){
    using namespace chrono;
    static auto start=steady_clock::now();
    return duration<double>(steady_clock::now()-start).count();
}
struct PairTable{
    Space E{true},A{false};
    vector<vector<int>> em,am,eg,ag;
    vector<int> repr,orbit=vector<int>(NE,-1),toRep=vector<int>(NE,-1),weight;
    // axis[g][m] is the axis of m after the site and colour operation g.
    int axis[NS][16]{};
    size_t rows()const{return repr.size()*NA;}
    int index(int e,int a)const{return orbit[e]*NA+ag[toRep[e]][a];}

    explicit PairTable(istream& in){
        Action all[16+NS];
        in.read((char*)all,sizeof(all));check(bool(in));
        for(int i=0;i<16+NS;i++){
            auto &g=all[i];
            (i<16?em:eg).push_back(E.table(g));
            (i<16?am:ag).push_back(A.table(g));
        }
        for(int i=0;i<16;i++){
            for(int j=0;j<NE;j++)check(em[i^8][em[i][j]]==j);
            for(int j=0;j<NA;j++)check(am[i^8][am[i][j]]==j);
        }
        for(int g=0;g<NS;g++){
            int used=0;
            for(int m=0;m<16;m++){
                // p n = m p. Colour actions commute with the site pullbacks.
                int image=-1;
                auto &p=all[16+g].p;
                for(int n=0;n<16;n++){
                    int j=0;
                    while(j<24 && p[all[n].p[j]]==all[m].p[p[j]])j++;
                    if(j==24){check(image<0);image=n;}
                }
                check(image>=0 && isA[image%8]==isA[m%8]);
                axis[g][m]=axisOf[image%8];
                used|=1<<image;
                for(int n=0;n<m;n++)check((axis[g][m]==axis[g][n])==
                                           (axisOf[m%8]==axisOf[n%8]));
            }
            check(used==65535);
        }
        for(int i=0;i<NE;i++)if(orbit[i]<0){
            int count=0;
            for(auto &g:eg)if(orbit[g[i]]<0){orbit[g[i]]=repr.size();count++;}
            repr.push_back(i);weight.push_back(count);
        }
        for(int i=0;i<NE;i++)for(int g=0;g<NS;g++)if(eg[g][i]==repr[orbit[i]]){
            toRep[i]=g;break;
        }
        for(auto x:toRep)check(x>=0);
        check(repr.size()==(NS==48?1608:6192));
    }
};
