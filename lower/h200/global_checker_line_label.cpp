// Sum labelled source paths and maximize compatible goal buckets per edge.
#include <array>
#include <algorithm>
#include <iostream>
#include <vector>
#include <cstdint>
using namespace std;
using State=array<unsigned char,60>;
State moveset[16];
unsigned char ok[256];
vector<uint64_t> keys;
State colors[60];
int mode;
static int hist[8][7][10000];
void visit(const State &x,int last,int left){
 const auto &c=colors[x[24]];
 uint64_t k=0;
 unsigned used=0;
 for(int j=24;j<34;j++){
    unsigned v=(mode==2?c[x[j]]:x[j])-24;
    k=k*(36-j)+v-__builtin_popcount(used&((1u<<v)-1));
    used|=1u<<v;
 }
 if(mode==1){
    used=0;
    for(int j=45;j<58;j++)if(j<51||j>=54){
        unsigned a=x[j],v=a-45-3*(a>=54);
        k=k*(12-__builtin_popcount(used))+v-__builtin_popcount(used&((1u<<v)-1));
        used|=1u<<v;
    }
 }else{
    for(int j=45;j<60;j++)if(j<51||j>=54){int a=mode==2?c[x[j]]:x[j]; k=k*4+(a-39-(a>=42));}
 }
 keys.push_back((7*k+6-left)*9+(last<0?8:last%8));
 if(!left)return;
 for(int m=0;m<16;m++)if(last<0||ok[mode==1?16*last+m:16*m+last]){
    State y{};
    for(int j=24;j<60;j++)y[j]=x[moveset[m][j]];
    visit(y,m,left-1);
 }
}
int main(int argc,char**){
 const int depth=argc==1?6:3;
 State root{};
 cin.read((char*)moveset,sizeof moveset);
 cin.read((char*)ok,sizeof ok);
 cin.read((char*)colors,sizeof colors);
 keys.reserve(6300000);
 while(cin.read((char*)root.data(),60)){
 for(mode=1;mode<3;mode++){
 State start=root; if(mode==1)for(int j=36;j<60;j++)start[j]=j;
 keys.clear();visit(start,-1,depth);
 sort(keys.begin(),keys.end());
 int best[8][7]={};
 for(size_t i=0,j;i<keys.size();i=j){
   int ct[9]={};
   for(j=i;j<keys.size()&&keys[j]/63==keys[i]/63;j++)++ct[keys[j]%9];
   if(j-i>=10000)return 2;
   for(int f=0;f<8;f++){
     int count=ct[8];
     for(int a=0;a<8;a++)if(ok[mode==1?16*a+f:16*f+a])count+=ct[a];
     for(int t=0;t<=int((keys[i]/9)%7)-(6-depth);t++)best[f][t]=mode==1?best[f][t]+count:max(best[f][t],count);
   }
   uint64_t base=mode==1?239500800:(1u<<24);
   if(j==keys.size()||keys[i]/63/base!=keys[j]/63/base){
      for(int f=0;f<8;f++)for(int t=0;t<7;t++){
         if(best[f][t]>=10000)return 3; ++hist[f][t][best[f][t]];
         best[f][t]=0;
      }
   }
 }
 for(int f=0;f<8;f++)for(int d=0;d<=6;d++)for(int i=1;i<10000;i++){
    auto &n=hist[f][d][i];
    if(n)cout<<mode<<" "<<f<<" "<<d<<" "<<i<<" "<<n<<'\n';
    n=0;
 }
 }
 }
}
