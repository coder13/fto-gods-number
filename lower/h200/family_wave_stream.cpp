// CPU factor experiment. Run in the staged input directory with ties.bin.
// No filtering. Order and every 64-bit scramble must match the frozen inputs.
#define FAMILY_WAVE_MANY_LIBRARY
#include <family_wave_many.cpp>
#include <cstring>
namespace streamtest {
using namespace many;
S compose[G][G];
struct Action {B pair[256],frame[12];};
Action action[G];
struct Range{U offset,count;};
Range rangeOf[N];
vector<L> packed;
void prepare(){
    using Key=array<B,28>;
    map<Key,S> index;
    auto combined=[](U g,U h){
        Key key;
        for(U i=0;i<16;i++)key[i]=renameMove[h][renameMove[g][i]];
        for(U i=0;i<12;i++)key[16+i]=frameMap[h][frameMap[g][i]];
        return key;
    };
    for(U i=0;i<16;i++)check(renameMove[0][i]==i,"identity moves");
    for(U i=0;i<12;i++)check(frameMap[0][i]==i,"identity frames");
    for(S g=0;g<G;g++){
        index.emplace(combined(0,g),g);
        for(U x=0;x<256;x++)action[g].pair[x]=renameMove[g][x&15]|(renameMove[g][x>>4]<<4);
        copy_n(frameMap[g],12,action[g].frame);
    }
    for(S g=0;g<G;g++)for(S h=0;h<G;h++)compose[g][h]=index.at(combined(g,h));
    packed.reserve(21531553);
    for(U e=0;e<N;e++){
        rangeOf[e]={U(packed.size()),U(ball[e].size())};
        for(auto& x:ball[e]){
            U d=x.word>>60;
            check(d<=8&&((x.word&((1ULL<<60)-1))>>(4*d))<12,"input");
            packed.push_back(x.word);
        }
    }
    cout<<"actions "<<index.size()<<" shared_bytes "<<packed.size()*8+sizeof(rangeOf)+sizeof(action)+sizeof(compose)<<endl;
}
// Low to high: edge ID 19, action 10, tail length 3, fixed tail 20.
// Sorted by the original reverse iteration. Shared lifts are never copied.
L describe(const Part& p){
    U g=0,tail=0;
    for(U k=p.n;k>0;){
        Link a=p.t[--k];g=compose[a.g][g];
        tail|=U(renameMove[g][a.m])<<(4*(p.n-1-k));
    }
    return p.e|(L(g)<<19)|(L(p.n)<<29)|(L(tail)<<32);
}
L* expand(L descriptor,L* out){
    Range r=rangeOf[descriptor&524287];
    const auto& a=action[(descriptor>>19)&1023];
    U n=(descriptor>>29)&7,tail=descriptor>>32;
    for(auto j=r.offset;j<r.offset+r.count;j++){
        L x=packed[j];
        U d=x>>60;
        U w=a.pair[x&255]|(U(a.pair[(x>>8)&255])<<8)|
            (U(a.pair[(x>>16)&255])<<16)|(U(a.pair[(x>>24)&255])<<24);
        L y=d==8?w:(w&((1u<<(4*d))-1));
        y|=L(a.frame[(x>>(4*d))&15])<<(4*d);
        *out++=(L(d+n)<<60)|(y<<(4*n))|tail;
    }
    return out;
}
void compare(U id,U count,bool fastFirst){
    vector<L> ref(count),out(count),desc;
    ifstream in("g"+to_string(id)+".right",ios::binary);
    check(bool(in.read((char*)ref.data(),8*count))&&in.peek()==EOF,"frozen input");
    double base=0,plan=0,emit=0;
    for(U i=0;i<2;i++){
        fill(out.begin(),out.end(),~L(0));
        L* dst=out.data();
        double start=seconds();
        if(i==fastFirst){
            pathsFor(id,5,[&](const Part& p){
                check(ball[p.e].size()<=size_t(out.data()+count-dst),"base size");
                for(auto& x:ball[p.e])*dst++=p.token(x);
            });
            base=seconds()-start;
        }else{
            L total=0;
            pathsFor(id,5,[&](const Part& p){
                if(!rangeOf[p.e].count)return;
                total+=rangeOf[p.e].count;desc.push_back(describe(p));
            });
            check(total==count,"plan size");
            double t=seconds();plan=t-start;
            for(L q:desc)dst=expand(q,dst);
            emit=seconds()-t;
        }
        check(dst==out.data()+count&&out==ref,"scramble mismatch");
    }
    cout<<"id "<<id<<" n "<<count<<" first "<<fastFirst<<" records "<<desc.size()<<" base "<<base<<" plan "<<plan<<" emit "<<emit<<endl;
}
}
int main(int argc,char** argv)try{
    using namespace streamtest;
    check(argc==2,"rounds");
    threads=2;init("model","control",1);build();double t=seconds();
    prepare();cout<<"common "<<t<<" prepare "<<seconds()-t<<endl;
    int rounds=stoi(argv[1]);check(rounds>0&&rounds<=2,"rounds");
    for(int j=0;j<rounds;j++){
        ifstream cases("cases");U id,count,h,duplicates,k=0;string tier;
        while(cases>>id>>count>>h>>tier>>duplicates)compare(id,count,(k+++j)%2);
        check(cases.eof()&&k==14,"cases");
    }
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
