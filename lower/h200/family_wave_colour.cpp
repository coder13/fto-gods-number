// Solve all 24 x 24 names of a pair of centre partitions at once.
// Lifted turns and inverse edge incidences are shared with the fixed-name control.
#define FAMILY_WAVE_MANY_LIBRARY
#include "family_wave_many.cpp"
namespace palette {
using namespace many;
constexpr U P=15400, M=P*P, K=576;
using Perm=array<B,4>;
Perm names[24];
B compose[24][24];
S transport[G][K];
U table[1<<21];
struct Key {U shape;S a,b;};
inline U index12(U x){return ((x>>4)<<1)|((x&3)<((x>>2)&3));}
inline Key classify(L x){
    U c=table[index12(((x>>12)&63)|((x>>24)&0xffffc0))];
    U d=table[index12((x&4095)|((x>>6)&0xfff000))];
    return {(c>>5)*P+(d>>5),S(c&31),S(d&31)};
}
void tables(){
    Perm p{0,1,2,3};U rank=0;
    do{names[rank++]=p;}while(next_permutation(p.begin(),p.end()));
    auto id=[](const Perm& p)->B{
        auto i=find(begin(names),end(names),p);
        check(i!=end(names),"colour permutation");return i-names;
    };
    for(B a=0;a<24;a++)for(B b=0;b<24;b++){
        Perm q;
        for(int k=0;k<4;k++)q[names[a][k]]=names[b][k];
        compose[a][b]=id(q);
    }
    // c_g moves the labels to the meeting frame. A successful renaming
    // there acts on the input by c_g^-1 rename c_g.
    for(auto g:many::colour)for(U k=0;k<K;k++){
        State remap=moves[16];
        for(int i=0;i<2;i++)for(int j=0;j<4;j++)
            remap[alph[i][j]]=alph[i][names[i?k%24:k/24][j]];
        auto a=mul(ic[g],mul(remap,col[g]));
        Perm q[2];
        for(int i=0;i<2;i++)for(int j=0;j<4;j++){
            B v=a[alph[i][j]];q[i][j]=digit[v-36];
            check(v==alph[i][q[i][j]],"bad palette");
        }
        transport[g][k]=24*id(q[0])+id(q[1]);
    }
    // The first ten labels determine the remaining pair up to its order.
    array<B,12> x={0,0,0,1,1,1,2,2,2,3,3,3};
    map<U,U> patterns;
    fill(begin(table),end(table),~U(0));
    U n=0;
    do{
        U raw=0,shape=0,r=0;Perm seq{},inv{4,4,4,4};
        for(B v:x){
            if(inv[v]==4){seq[r]=v;inv[v]=r++;}
            shape=4*shape+inv[v];raw=4*raw+v;
        }
        U i=index12(raw);check(table[i]==~U(0),"prefix collision");
        U h=patterns.emplace(shape,patterns.size()).first->second;
        table[i]=32*h+id(seq);n++;
    }while(next_permutation(x.begin(),x.end()));
    check(n==369600&&patterns.size()==P,"palette census");
}
struct Row{U next,part,idx;S a,b;};
struct Hit{L left,right;U input;S g,h;};
static_assert(sizeof(Hit)==24);
struct Index{
    vector<L> bits;
    vector<U> base,head;
    vector<Row> rows;
    vector<Part> paths;
    inline U at(U key)const{
        U i=key>>6;
        L bit=L(1)<<(key&63),v=bits[i];
        if(!(v&bit))return ~U(0);
        return base[i]+__builtin_popcountll(v&(bit-1));
    }
    void buildTable(U f){
        pathsFor(f,rightDepth,[&](const Part& t){paths.push_back(t);});
        size_t n=0;for(auto& t:paths)n+=ball[t.e].size();
        check(n<(1u<<26),"oversized solved bucket");
        bits.resize((M+63)/64);
        base.resize(bits.size());rows.reserve(n);
        for(U i=0;i<paths.size();i++){
            auto& t=paths[i];auto& a=ball[t.e];auto plan=t.plan(solved,moves[16]);
            for(U j=0;j<a.size();j++){
                auto z=classify(plan.fast(a[j].site));
                bits[z.shape>>6]|=L(1)<<(z.shape&63);
                rows.push_back({z.shape,i,j,z.a,z.b});
            }
        }
        U total=0;
        for(U i=0;i<bits.size();i++){base[i]=total;total+=__builtin_popcountll(bits[i]);}
        head.assign(total,~U(0));
        for(U i=0;i<rows.size();i++){
            auto& b=rows[i];auto slot=at(b.next);
            check(slot<total,"rank");b.next=head[slot];head[slot]=i;
        }
    }
};
void process(U f,ostream& output,U jobs){
    auto begin=seconds();
    Index r;r.buildTable(f);
    double built=seconds()-begin;
    cerr<<"right "<<r.rows.size()<<" patterns "<<r.head.size()<<" build "<<built<<endl;
    struct Batch{
        vector<Hit> answers;
        L left=0,good=0,pairs=0,home=0;
    };
    L left=0,good=0,pairs=0,all=0,home=0;
    auto scan=[&](U j,Batch& out,vector<L>& seen){
        fill(seen.begin(),seen.end(),0);
        for(auto& a:back(f,targets[j].body))pathsFor(a.e,leftDepth,[&](const Part& t){
            if(ball[t.e].empty())return;
            auto plan=t.plan(a.lab,a.site);
            out.left+=ball[t.e].size();
            for(auto& x:ball[t.e]){
                auto z=classify(plan.fast(x.site));
                auto slot=r.at(z.shape);
                if(slot==~U(0))continue;
                out.good++;
                S l=x.row>>48;
                for(U q=0;q<t.n;q++){
                    auto b=t.t[q];l=symCorner[b.g][moveCorner[b.m][l]];
                }
                for(U i=r.head[slot];i!=~U(0);i=r.rows[i].next){
                    out.pairs++;
                    auto& b=r.rows[i];auto& u=r.paths[b.part];
                    S k=ball[u.e][b.idx].row>>48;
                    for(U q=0;q<u.n;q++){
                        auto h=u.t[q];k=symCorner[h.g][moveCorner[h.m][k]];
                    }
                    S row=symCorner[strip[a.h]][pull[l][symCorner[a.h][symCorner[reverseSym[a.g]][k]]]];
                    U name=transport[a.g][24*compose[z.a][b.a]+compose[z.b][b.b]];
                    U key=name*C+row;
                    L bit=L(1)<<(key&63);
                    if(seen[key>>6]&bit)continue;
                    seen[key>>6]|=bit;out.home+=name==0;
                    out.answers.push_back({t.token(x),u.token(ball[u.e][b.idx]),key,a.g,a.h});
                }
            }
        });
    };
    // Limit outstanding receipts. Workers share immutable paths and indices,
    // with a private corner bitmap. Serialize only the deterministic output.
    for(U j=0;j<targets.size();){
        U count=min<U>(jobs*8,targets.size()-j);
        vector<Batch> batch(count);
        atomic<U> cursor{0};
        auto worker=[&]{
            vector<L> seen(K*C/64);
            for(;;){
                U i=cursor.fetch_add(1,memory_order_relaxed);
                if(i>=count)return;
                scan(j+i,batch[i],seen);
            }
        };
        vector<thread> pool;
        for(U i=1;i<min(count,jobs);i++)pool.emplace_back(worker);
        worker();for(auto& t:pool)t.join();
        for(auto& x:batch){
            left+=x.left;good+=x.good;pairs+=x.pairs;home+=x.home;
            U n=x.answers.size();all+=n;
            output.write((const char*)&n,sizeof n);
            output.write((const char*)x.answers.data(),n*sizeof(Hit));
        }
        j+=count;
        if(j%32==0)cerr<<"through "<<j<<" hits "<<all<<" elapsed "<<seconds()-begin<<endl;
    }
    output.flush();check(output.good(),"receipt write");
    cerr<<"templates "<<targets.size()<<" families "<<K*targets.size()<<" left "<<left<<" compatible "<<good
        <<" pairs "<<pairs<<" hits "<<all<<" home "<<home<<" elapsed "<<seconds()-begin<<endl;
}
}
int main(int argc,char** argv)try{
    check(argc==6||argc==7,"model panel count bucket output [workers]");
    int jobs=argc==7?stoi(argv[6]):1;
    check(jobs>=1&&jobs<=16,"workers");
    U n=stoul(argv[3]),f=stoul(argv[4]);
    check(n&&f<N,"query");
    threads=2;many::init(argv[1],argv[2],n);
    for(auto& t:many::targets)for(B c=36;c<44;c++)
        check(count(t.body.begin()+36,t.body.end(),c)==3,"unbalanced centres");
    many::leftDepth=2;many::rightDepth=5;
    many::build();many::cornersInit();palette::tables();
    cerr<<"setup "<<seconds()<<endl;
    ofstream out(argv[5],ios::binary);check(out.good(),"output");
    palette::process(f,out,jobs);
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
