// Keep all edge-triple matches modulo the 12 goal frames.
#include <array>
#include <vector>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <chrono>
#include <string>
using namespace std;
using B=uint8_t;
using P=array<B,12>;
struct Trip {B a,b,c;};
struct Pair {B r;Trip u,v;};
static_assert(sizeof(Pair)==7);
struct Slot {uint64_t key=0;int head=-1;};
struct Rec{P inv;Trip t;B d,i;int next;};
P tr[2][81],rot[12];
int low[2][81],norm[12],rel[12][12];
P mul(P a,P b){P c;for(int i=0;i<12;i++) c[i]=a[b[i]];return c;}
P inv(P a){P b;for(int i=0;i<12;i++) b[a[i]]=i;return b;}
B label(P p){for(int k=0;k<12;k++)if(!p[k])return norm[k];abort();}
uint64_t pack(P p){uint64_t k=0;assert(p[0]==0);for(int i=1;i<12;i++)k=(k<<4)|p[i];return k;}
template<class T> T get(FILE*f){T x;assert(fread(&x,sizeof(x),1,f)==1);return x;}
struct Index{
 vector<Slot> map;vector<Rec> rows;
 Slot& find(uint64_t x){
   unsigned k=(x*11400714819323198485ull)>>(64-21);
   while(map[k].key && map[k].key!=x)k=(k+1)&((1u<<21)-1);
   return map[k];
 }
 void build(int s){
   map.resize(1<<21);rows.reserve(531441);
   for(int a=0;a<81;a++)for(int b=0;b<81;b++)for(int c=0;c<81;c++){
    P p=mul(mul(tr[s][a],tr[1-s][b]),tr[s][c]);
    B d=low[s][a]+low[1-s][b]+low[s][c],i=label(p);
    uint64_t key=pack(mul(p,rot[i]));auto &v=find(key);
    rows.push_back({inv(p),{B(a),B(b),B(c)},d,i,v.head});v.key=key;v.head=rows.size()-1;
   }
 }
} idx[2];
int main(){
 auto start=chrono::steady_clock::now(); FILE*f=fopen("edges.dat","rb");assert(f);
 for(int s:{0,1}) for(int a=0;a<81;a++){tr[s][a]=get<P>(f);low[s][a]=get<B>(f);}
 for(int j=0;j<12;j++){rot[j]=get<P>(f);norm[rot[j][0]]=j;}
 for(int i=0;i<12;i++)for(int j=0;j<12;j++){
   assert(norm[rot[i][0]]==i);P v=mul(rot[i],inv(rot[j]));int k=norm[v[0]];assert(v==rot[k]);rel[i][j]=k;
 }
 for(int s:{0,1})idx[s].build(s);
 unsigned tasks=get<unsigned>(f);long count=0;
 for(unsigned t=0;t<tasks;t++){
   FILE*out=fopen((to_string(t)+".bin").c_str(),"wb");assert(out);
   int which=get<B>(f);P target=get<P>(f);B d=get<B>(f);fputc(d,out);
   for(int k=0;k<24;k++){auto p=get<P>(f);assert(fwrite(&p,12,1,out)==1);}
   for(int s=0;s<2;s++){
     vector<Pair> pairs; pairs.reserve(20000);
     auto &tab=idx[1-s];
     if(which==s||which==2)for(auto &u:idx[s].rows){
       auto x=mul(u.inv,target);int j=label(x);auto key=pack(mul(x,rot[j]));
       for(int k=tab.find(key).head;k!=-1;k=tab.rows[k].next){
         auto &v=tab.rows[k];if(u.d+v.d>d)continue;
         auto frame=rel[v.i][j];
         assert(mul(inv(v.inv),rot[frame])==x);
         pairs.push_back({B(frame),u.t,v.t});
       }
     }
     uint32_t n=pairs.size();count+=n;assert(fwrite(&n,4,1,out)==1);if(n)assert(fwrite(pairs.data(),7,n,out)==n);
   }
   assert(!fclose(out));
   if(t%40==0||t+1==tasks)fprintf(stderr,"%u/%u %.3f s, %ld matches\n",t+1,tasks,chrono::duration<double>(chrono::steady_clock::now()-start).count(),count);
 }
 assert(fgetc(f)==EOF);fclose(f);
}
