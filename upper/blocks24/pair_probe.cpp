// A parent record contains the 12 marked coordinates, 6 on each side.
// Time all 16 one-move children, with the parent coordinates already ranked.
#include "pair.hpp"
#include <sys/resource.h>
#include <iomanip>
#include <numeric>

struct Mark{int edge,centre;};
using Parent=array<Mark,12>;
using Score=array<array<uint8_t,2>,16>;
static_assert(sizeof(Score)==32);
using Rename=array<array<uint8_t,16>,12>;
struct Bench{
    vector<uint8_t> dist;
    Rename rename{};
    const PairTable& t;
    explicit Bench(PairTable& tab):dist(tab.rows(),255),t(tab){
        // Relax towards the solved frames. Keep equivalent centre rows.
        for(int g=0;g<NS;g++){
            int e=t.eg[g][t.E.start()];
            if(e==t.repr[t.orbit[e]])dist[t.orbit[e]*NA+t.ag[g][t.A.start()]]=0;
        }
        L seen=0;
        vector<int> unseen(NA);
        for(int d=0;d<=10;d++){
            L mass=0;
            for(int i=0;i<(int)t.repr.size();i++){
                auto row=dist.data()+i*NA;
                int n=0;
                for(int a=0;a<NA;a++){
                    if(row[a]==d)mass+=t.weight[i];
                    if(row[a]==255)unseen[n++]=a;
                }
                for(int m=0;m<16 && n;m++){
                    int e=t.em[m][t.repr[i]],g=t.toRep[e];
                    auto p=dist.data()+t.orbit[e]*NA;
                    auto &a1=t.am[m],&a2=t.ag[g];
                    int left=0;
                    for(int j=0;j<n;j++){
                        int a=unseen[j];
                        if(p[a2[a1[a]]]==d)row[a]=d+1;
                        else unseen[left++]=a;
                    }
                    n=left;
                }
            }
            cout<<"depth "<<d<<" "<<mass<<endl;
            seen+=mass;
        }
        check(seen==L(NE)*NA);
    }

    // Each transformed child's move is in the canonical marked-pair frame.
    template<int K> void probe(const Parent& input,Score& output)const{
        output={};
        for(int j=0;j<K;j++){
            auto [e,a]=input[j];
            auto &r=rename[j];
            for(int m=0;m<16;m++){
                int k=r[m];
                uint8_t v=dist[t.index(t.em[k][e],t.am[k][a])];
                uint8_t &h=output[m][j/6];
                h=max(h,v);
            }
        }
    }
    template<int K> void timing(const vector<Parent>& parents,vector<Score>& out)const{
        vector<double> times;
        L control=0;
        for(int round=0;round<8;round++){
            auto start=seconds();
            for(size_t i=0;i<parents.size();i++)probe<K>(parents[i],out[i]);
            auto end=seconds();
            if(round)times.push_back(1.e9*(end-start)/(parents.size()*16));
            L c=0;
            for(auto& p:out)for(auto v:p)c+=v[0]+v[1];
            if(round)check(c==control);
            else control=c;
        }
        sort(times.begin(),times.end());
        cout<<"cost "<<K<<" "<<times[3]<<" "<<times.front()<<" "<<times.back()
            <<" "<<control<<endl;
    }
};
int main(int argc,char**argv){
    check(argc==2);
    seconds();
    PairTable t(cin);
    Bench b(t);
    cout<<fixed<<setprecision(5)<<"setup "<<seconds()<<" "<<b.dist.size()<<" "
        <<(16*(NE+NA)+2*NE+NS*NA)*sizeof(int)<<endl;
    cin.read((char*)&b.rename,sizeof(b.rename));check(bool(cin));
    vector<Parent> parents;
    array<array<T,2>,12> raw{};
    static_assert(sizeof(raw)==144);
    while(cin.read((char*)&raw,sizeof(raw))){
        Parent p{};
        for(int j=0;j<12;j++)
            p[j]={t.E.rank.at(key(raw[j][0],true)),t.A.rank.at(key(raw[j][1],false))};
        parents.push_back(p);
    }
    check(!parents.empty() && cin.eof() && cin.gcount()==0);
    cout<<"parents "<<parents.size()<<endl;
    vector<Score> out(parents.size());
    b.timing<1>(parents,out);
    b.timing<6>(parents,out);
    b.timing<12>(parents,out);
    ofstream f(argv[1],ios::binary);
    f.write((char*)out.data(),sizeof(Score)*out.size());f.close();check(bool(f));
    rusage r{};check(getrusage(RUSAGE_SELF,&r)==0);
#ifdef __APPLE__
    cout<<"peak "<<r.ru_maxrss<<endl;
#else
    cout<<"peak "<<r.ru_maxrss*1024LL<<endl;
#endif
}
