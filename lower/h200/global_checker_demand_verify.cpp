// Bellman certificate test. Uses the native edge section and row ranks,
// but neither the direction-switching search nor its permutation kernel.
#define DEMAND_JOIN_LIBRARY
#include "global_checker_demand_join.cpp"
namespace demand {
// Three four-site lookup tables in place of two six-site scatters.
vector<U> packed(N);
struct CheckPerm {
    U part[3][256]{};
    explicit CheckPerm(const Rel& r){
        for(U j=0;j<12;j++)for(U i=0;i<256;i++){
            U k=r.slots[j],v=r.name[(i>>(2*(k%4)))&3];
            part[k/4][i]|=((v&1)+((v>>1)<<12))<<j;
        }
    }
    U operator()(U i)const{
        U x=packed[i];
        return rank24(part[0][x&255]|part[1][(x>>8)&255]|part[2][x>>16]);
    }
};
using Key=pair<E,array<B,4>>;
Key after(const Key& first,const Key& second){
    Key z{product(first.first,second.first),{}};
    for(U i=0;i<4;i++)z.second[i]=second.second[first.second[i]];
    return z;
}
vector<Key> generators(const Block& g){
    set<Key> want;
    for(auto& r:g.stabilizer)want.emplace(r.slots,r.name);
    Key unit{mass::unit,{0,1,2,3}};
    set<Key> have{unit};
    vector<Key> gens;
    for(auto& r:want)if(!have.count(r)){
        gens.push_back(r);
        vector<Key> q(have.begin(),have.end());
        for(U j=0;j<q.size();j++)for(auto& t:gens){
            auto z=after(q[j],t);
            ck(want.count(z),"stabilizer not closed");
            if(have.insert(z).second)q.push_back(z);
        }
    }
    ck(want==have,"missing symmetry");
    return gens;
}
void verifyPalette(){
    // Compute the change by first going to a free corner orientation
    // and then undoing the new corners after a real A turn.
    set<E> cycles;
    for(auto& k:H[1].core){
        P x=prod(k,mv[F[0][0]]);
        cycles.insert(restrictTo(prod(x,inv(lift(x))),A));
    }
    ck(cycles.size()==320,"cycle orbit");
    vector<B> lower(N);
    for(auto& p:cycles){
        CheckPerm t({p,{0,1,2,3}});
        for(U i=0;i<N;i++){
            int a=local[i],b=local[t(i)];
            ck(abs(a-b)<=1,"palette skip");
            lower[i]|=b<a;
        }
    }
    for(U i=0;i<N;i++){
        ck((local[i]==0)==(unpack(bits[i])==start),"palette origin");
        ck(local[i]==0||lower[i],"palette stuck");
    }
}
void verifyGraph(){
    for(U i=0;i<N;i++){
        E x=unpack(bits[i]);
        ck(rank24(code(x))==i,"rank");
        for(U j=0;j<12;j++)packed[i]|=U(x[j])<<(2*j);
    }
    verifyPalette();
    vector<vector<B>> lower(blocks.size(),vector<B>(N));
    vector<vector<Key>> gens;
    for(auto& g:blocks)gens.push_back(generators(g));
    L inspected=0;
    for(U h=0;h<blocks.size();h++){
        auto& g=blocks[h];
        for(auto& k:gens[h]){
            CheckPerm t({k.first,k.second});
            for(U i=0;i<N;i++)ck(g.depth[i]==g.depth[t(i)],"stabilizer changed depth");
        }
        vector<U> ends;
        for(U i=0;i<N;i++){
            int a=g.depth[i];
            ck((a==0)==(h==0&&bits[i]==code(start)),"edge origin");
            if(a!=5&&a!=6)ends.push_back(i);
        }
        // A jump of two must have an endpoint outside layers 5 and 6.
        // Each physical edge is traversable in either direction, up to
        // the stabilizers checked above.
        for(auto& arc:g.next){
            CheckPerm t(arc.transform);
            auto& dest=blocks[arc.to].depth;
            inspected+=ends.size();
            for(U i:ends){
                U j=t(i);
                int a=g.depth[i],b=dest[j];
                ck(abs(a-b)<=1,"edge skip");
                if(a>b)lower[h][i]=1;
                if(b==5&&a==4)lower[arc.to][j]=1;
            }
        }
    }
    for(U h=0;h<blocks.size();h++){
        auto& g=blocks[h];
        vector<U> six;
        for(U i=0;i<N;i++){
            if(g.depth[i]==6)six.push_back(i);
            if(g.depth[i]==5&&!lower[h][i]){
                auto x=unpack(bits[i]);
                for(auto& r:g.stabilizer)
                    if(lower[h][rank24(code(r.apply(x)))]){lower[h][i]=1;break;}
            }
            ck(g.depth[i]==6||g.depth[i]==0||lower[h][i],"missing predecessor");
        }
        for(auto& arc:g.next){
            if(six.empty())break;
            auto& dest=blocks[arc.to].depth;
            U n=0;
            inspected+=six.size();
            CheckPerm t(arc.transform);
            for(U i:six)if(dest[t(i)]!=5)six[n++]=i;
            six.resize(n);
        }
        ck(six.empty(),"layer six stuck");
    }
    cout<<"verified "<<N<<" "<<N*blocks.size()<<" "<<inspected<<endl;
}
}
int main(int argc,char**argv)try{
    using namespace demand;
    ck(argc==2,"pass table");
    setup();initRows();geometry();readTable(argv[1]);
    verifyGraph();
    return 0;
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
