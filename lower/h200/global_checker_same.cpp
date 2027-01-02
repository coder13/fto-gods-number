// AA: make a reusable incidence table for the unrestricted outer factors.
// A hit is necessary, not sufficient, for a solution under a length cap.
#ifndef GLOBAL_CHECKER_SAME_LIBRARY
#define main directVolume
#include "six_axis_volume.cpp"
#undef main
#endif

namespace same {
#ifdef GLOBAL_CHECKER_SAME_LIBRARY
// A rotation may reverse the canonical order of a commuting pair in
// the second axis block. Keep the smaller first face across both ways
// of writing that pair. Otherwise both leading pairs can be minimal.
bool keepDouble[16][16][16]{};
int firstTurn;
void prepareDouble(){
    int turns[12][16];
    for(int g=0;g<12;g++)for(int j=0;j<16;j++){
        auto p=prod(prod(inv(rot[g]),mv[j]),rot[g]);
        auto k=find(mv,mv+16,p)-mv;
        ck(k<16,"turn conjugate");turns[g][j]=k;
    }
    for(int a=0;a<16;a++)for(int b=0;b<16;b++)for(int c=0;c<16;c++){
        if(!cells::leading[a][b]||b%8>=c%8||!cells::sameAxis[b][c])continue;
        bool keep=true;
        for(auto& t:turns)if(t[a]==a&&t[c]%8<b%8)keep=false;
        keepDouble[a][b][c]=keep;
    }
}
#endif
using Key=uint16_t;
constexpr U order=11520, even12=239500800, templates=21650, columns=31192;
constexpr U stride=(columns+63)/64;
constexpr Key missing=65535;
constexpr E one={0,1,2,3,4,5,6,7,8,9,10,11};
E product(const E& p,const E& q){
    E out;
    for(int i=0;i<12;i++)out[i]=p[q[i]];
    return out;
}
E back(const E& p){
    E out;
    for(int i=0;i<12;i++)out[p[i]]=i;
    return out;
}
inline U code(const E& labels){
    U k=0;
    for(int i=0;i<12;i++)k=(k<<2)|labels[i];
    return k;
}
inline U columnCode(const E& p){
    U k=0;
    for(int i=0;i<12;i++)k=(k<<2)|(p[i]/3);
    return k;
}
// On even permutations the last two images are forced by the first ten.
inline U rankEven(const E& x){
    U mask=4095,r=0;
    for(int i=0;i<10;i++){
        U v=1U<<x[i];
        r=r*(12-i)+__builtin_popcount(mask&(v-1));mask^=v;
    }
    return r;
}
bool odd(const E& x){
    int n=0;
    for(U i=0;i<12;i++)for(U j=0;j<i;j++)n^=x[j]>x[i];
    return n;
}
struct Support {
    vector<Key> which,where;
    vector<L> bits;
    vector<E> via,invVia,reps,rows;
    vector<U> weight,loads,degree,raw;
    void init(){
        which.assign(even12,missing);
        where.assign(1<<24,missing);
        bits.assign(templates*stride,0);
        loads.resize(columns);degree.resize(columns);
        vector<E> gamma;
        for(auto p:H[0].core){
            E v=restrictTo(p,Bset);
            ck(!odd(v),"odd V");
            via.push_back(v);invVia.push_back(back(v));
            bool ok=true;
            for(int i=0;i<12;i++)ok&=v[i]/3==v[i/3*3]/3;
            if(ok)gamma.push_back(v);
        }
        ck(gamma.size()==12&&set<E>(via.begin(),via.end()).size()==order,"lift count");
        E y{};
        for(int i=0;i<12;i++)y[i]=i/3;
        ck(y==colors(sol,Bset),"solved palette order");
        do{
            if(where[code(y)]!=missing)continue;
            U j=rows.size(),count=0;
            for(auto v:gamma){
                E z{};
                for(int k=0;k<12;k++)z[v[k]]=v[3*y[k]]/3;
                auto& a=where[code(z)];
                if(a==missing){a=j;count++;}
                ck(a==j,"intersecting colour orbits");
            }
            ck(count&&12%count==0,"column size");weight.push_back(count);rows.push_back(y);
        }while(next_permutation(y.begin(),y.end()));
        ck(rows.size()==columns&&accumulate(weight.begin(),weight.end(),0U)==369600,"columns");
    }
    bool reaches(U i,U j)const{return (bits[i*stride+(j>>6)]>>(j&63))&1;}
    void build(){
        init();
        U count=0;
        E q=one;
        for(U i=0;i<even12;i++){
            if(which[i]==missing){
                E rep=q;
                if(odd(rep))swap(rep[10],rep[11]);
                ck(rankEven(rep)==i,"rank enumeration");
                U t=reps.size(),added=0,n=0;
                ck(t<templates,"class overflow");
                reps.push_back(rep);
                for(U k=0;k<order;k++){
                    auto p=product(via[k],product(rep,invVia[k]));
                    auto& key=which[rankEven(p)];
                    if(key!=missing){ck(key==t,"orbit collision");continue;}
                    key=t;added++;
                    U j=where[columnCode(p)];
                    ck(j<columns,"unbalanced output");
                    loads[j]++;
                    if(!reaches(t,j)){
                        degree[j]++;n+=weight[j];
                        bits[t*stride+(j>>6)]|=L(1)<<(j&63);
                    }
                }
                ck(added&&order%added==0&&n<=added,"class size");
                count+=added;raw.push_back(n);
            }
            bool a=next_permutation(q.begin(),q.end());
            bool b=next_permutation(q.begin(),q.end());
            ck(a&&b==(i+1<even12),"pair iteration");
        }
        ck(count==even12&&reps.size()==templates,"class partition");
        for(U j=0;j<columns;j++)
            ck(loads[j]==648*weight[j]&&degree[j]<=648&&degree[j],"column mass");
    }
    void report(){
        auto stats=[](const string& tag,vector<U> a){
            sort(a.begin(),a.end());
            cout<<tag<<" "<<a.size()<<" "<<a.front()<<" "<<a[a.size()/2]<<" "<<a.back()
                <<" "<<accumulate(a.begin(),a.end(),L(0))<<endl;
        };
        stats("width",raw);stats("degree",degree);
        cout<<"memory "<<bits.size()*sizeof(L)<<" "<<which.size()*sizeof(Key)
            <<" "<<where.size()*sizeof(Key)<<endl;
        // Check every column against independently generated S-preserving
        // permutations by composing each of its 648 possible even lifts.
        vector<E> fix;
        constexpr B three[6][3]={{0,1,2},{0,2,1},{1,0,2},{1,2,0},{2,0,1},{2,1,0}};
        for(int i=0;i<1296;i++){
            E v{};
            int w=i;
            for(int k=0;k<12;k+=3,w/=6)
                for(int a=0;a<3;a++)v[k+a]=k+three[w%6][a];
            if(!odd(v))fix.push_back(v);
        }
        ck(fix.size()==648,"column lifts");
        vector<U> seen(templates,columns);
        L probes=0;
        for(U j=0;j<columns;j++){
            E p{},next={0,3,6,9};
            for(int i=0;i<12;i++)p[i]=next[rows[j][i]]++;
            if(odd(p)){
                auto f=one;swap(f[0],f[1]);p=product(f,p);
            }
            ck(!odd(p)&&columnCode(p)==code(rows[j]),"even lift");
            U matches=0;
            for(auto& f:fix){
                auto t=which[rankEven(product(f,p))];
                ck(t<templates&&reaches(t,j),"reverse mismatch");
                if(seen[t]!=j){matches++;seen[t]=j;}
                probes++;
            }
            ck(matches==degree[j],"missing reverse entries");
        }
        cout<<"reverse "<<probes<<" complete "<<columns<<endl;
    }
};
}
#ifndef GLOBAL_CHECKER_SAME_LIBRARY
int main()try{
    auto start=chrono::steady_clock::now();
    setup();same::Support s;s.build();s.report();
    cerr<<"seconds "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
#endif
