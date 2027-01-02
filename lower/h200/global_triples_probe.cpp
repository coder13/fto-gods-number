// Sample uniformly random normal prefixes from archived family roots.
// Count joint rejections for all 24^2 label permutations without expanding them.
#define GLOBAL_CONDITION_LIBRARY
#include "global_condition.cpp"
#include <random>
using Table=array<B,440>;
int triple[4096],matching[65536];
array<int,60> label;
void prepare(){
    int n=0;
    for(int a=0;a<12;a++)for(int b=a+1;b<12;b++)for(int c=b+1;c<12;c++)
        triple[(1<<a)|(1<<b)|(1<<c)]=n++;
    array<int,4> p{0,1,2,3};
    do{
        int bits=0;
        for(int i=0;i<4;i++)bits|=1<<(4*i+p[i]);
        for(int i=0;i<65536;i++)if((i&bits)==bits)matching[i]++;
    }while(next_permutation(p.begin(),p.end()));
    for(int i=0;i<8;i++)label[color[i]]=i%4;
}
// Return the number of label assignments passing both sides and mark
// whether the particular labelled input itself passes.
int compatible(const Table& t,const Perm& x,const Perm& p,const Perm& c,bool& actual){
    int total=1;
    actual=true;
    for(int s=0;s<2;s++){
        int group[4]={},mask=0;
        for(int j=0;j<12;j++)group[label[c[x[p[site[s*12+j]]]]]]|=1<<j;
        for(int k=0;k<4;k++){
            ck(__builtin_popcount(group[k])==3,"colour count");
            auto possible=t[220*s+triple[group[k]]];
            actual&=bool(possible&(1<<k));
            mask|=possible<<(4*k);
        }
        total*=matching[mask];
        if(!total){actual=false;break;}
    }
    return total;
}
using Allow=array<B,256>;
U ways[17][17];
Allow allow;
void counts(){
    for(auto& v:ways[0])v=1;
    for(int n=1;n<=16;n++)for(int a=0;a<=16;a++)for(int m=0;m<16;m++)
        if(a==16 || allow[16*a+m])ways[n][a]+=ways[n-1][m];
}
int main(int argc,char** argv)try{
    ck(argc==3,"edges directory");
    setup(argv[1],false);prepare();
    Perm p[576],c[576];
    for(int j=0;j<576;j++){read(p[j]);read(c[j]);}
    read(allow);counts();
    vector<Perm> bases;Perm b;
    while(cin.read((char*)b.data(),60))bases.push_back(b);
    ck(!bases.empty() && cin.gcount()==0,"roots");
    mt19937_64 rng(2381457);
    for(int d=7;d<=11;d++){
        ofstream accepted,all,paths;
        if(d<=9){
            accepted.open(string(argv[2])+"/accepted"+to_string(d),ios::binary);
            all.open(string(argv[2])+"/all"+to_string(d),ios::binary);
            paths.open(string(argv[2])+"/paths"+to_string(d),ios::binary);
        }
        vector<Table> tab(N);
        ifstream f(string(argv[2])+"/t"+to_string(d),ios::binary);
        ck(bool(f.read((char*)tab.data(),N*sizeof(Table))),"table");
        U samples=0,seen=0,live=0,admitted=0,known=0;
        vector<B> possible(N);
        for(int i=0;i<N;i++)possible[i]=any_of(tab[i].begin(),tab[i].end(),[](B v){return v!=0;});
        for(auto& x:bases)for(int q=0;q<2048;q++){
            Perm r=x;int a=16;B prefix[16]{};
            for(int n=23-d;n>0;n--){
                U val=uniform_int_distribution<U>(0,ways[n][a]-1)(rng);
                int m=0;
                for(;m<16;m++)if(a==16 || allow[16*a+m]){
                    if(val<ways[n-1][m])break;
                    val-=ways[n-1][m];
                }
                ck(m<16,"normal route");a=m;prefix[23-d-n]=m;
                Perm y=r;
                for(int j=24;j<60;j++)r[j]=y[moves[m][j]];
            }
            Edge e;for(int j=0;j<12;j++)e[j]=r[j+24]-24;
            auto u=canonical(e,0);
            ++samples;
            if(d<=9){
                all.write((char*)r.data()+24,36);
                paths.write((char*)prefix,23-d);
            }
            if(!possible[u.to])continue;
            ++seen;
            bool hit;
            int count=compatible(tab[u.to],r,p[u.tag],c[u.tag],hit);
            ck(!hit||count>0,"lost original");
            live+=count!=0;admitted+=count;known+=hit;
            if(count && d<=9)accepted.write((char*)r.data()+24,36);
        }
        if(d<=9){
            accepted.close();all.close();paths.close();
            ck(bool(accepted)&&bool(all)&&bool(paths),"sample output");
        }
        cout<<d<<" "<<bases.size()<<" "<<samples<<" "<<seen<<" "<<live<<" "<<admitted<<" "<<known<<endl;
    }
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
