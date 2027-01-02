// Collision energy of projected half paths. Hash collisions only raise a bound.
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
void visit(const State &x,int last,int left){
 const auto &c=colors[x[24]];
 uint64_t k=0;
 for(int j=24;j<36;j++)k=k*12+((mode==2?c[x[j]]:x[j])-24);
 if(mode!=1){
    for(int j=45;j<60;j++)if(j<51||j>=54){int a=mode==2?c[x[j]]:x[j]; k=k*4+(a-39-(a>=42));}
 }
 keys.push_back(k);
 if(!left)return;
 for(int m=0;m<16;m++)if(last<0||ok[16*last+m]){
    State y{};
    for(int j=24;j<60;j++)y[j]=x[moveset[m][j]];
    visit(y,m,left-1);
 }
}
int main(){
 State root{};
 cin.read((char*)moveset,sizeof moveset);
 cin.read((char*)ok,sizeof ok);
 cin.read((char*)colors,sizeof colors);
 keys.reserve(6300000);
 while(cin.read((char*)root.data(),60)){
 for(mode=0;mode<3;mode++){
 keys.clear();visit(root,-1,6);
 sort(keys.begin(),keys.end());
 int hist[10000]={}; uint64_t energy=0,n=0,peak=0;
 for(size_t i=0,j;i<keys.size();i=j){
   for(j=i+1;j<keys.size()&&keys[j]==keys[i];j++){}
   if(j-i>=10000)return 2; ++hist[j-i]; ++n;energy+=(j-i)*(j-i);peak=max<uint64_t>(peak,j-i);
 }
 cout<<mode<<" "<<keys.size()<<" "<<n<<" "<<energy<<" "<<peak; for(int i=1;i<10000;i++)if(hist[i])cout<<" "<<i<<" "<<hist[i];cout<<endl;
 }
 }
}
