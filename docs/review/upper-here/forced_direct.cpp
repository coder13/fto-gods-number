// Enumerate all 369,600 palettes directly. The selected palette set is
// expanded just once using the supplied side-preserving symmetries.
#define main capacity_main
#include "selected.cpp"
#undef main
void hexrow(const X &a){for(int i:a)printf("%02x",i);}
int main(){
 init();
 set<P> two;
 map<P,pair<int,int>> witness;
 for(int i=0;i<16;i++)for(int j=0;j<16;j++){
  P p=act(mv[i],mv[j]);if(p==id||find(mv,mv+16,p)!=mv+16)continue;
  two.insert(p);witness.emplace(p,make_pair(i,j));
 }
 assert(two.size()==208);
 vector<pair<X,pair<int,int>>> entrances;
 for(auto &a:two)entrances.push_back({proj(a),witness.at(a)});
 int target[N];fill_n(target,N,-1);for(int i=0;i<24;i++)target[lookup(chosen[i]).orbit]=i;
 X x=colors(goal[0]);sort(x.begin(),x.end());
 map<X,int> pre;map<int,int> hist,degree;
 int incoming[24]={},distance[3]={};bool example[24]={};
 do{
  if(target[lookup(x).orbit]>=0){distance[0]++;pre[x]+=0;continue;}
  bool near=false;
  for(auto &p:mv)if(target[lookup(act(x,proj(p))).orbit]>=0)near=true;
  if(near){distance[1]++;continue;}
  distance[2]++;
  X y;int n=0,orbit=-1;pair<int,int> word;
  for(auto &[p,w]:entrances){
   X z=act(x,p);int i=target[lookup(z).orbit];
   if(i>=0){y=z;n++;orbit=i;word=w;}
  }
  assert(n);degree[n]++;
  if(n==1){
   incoming[orbit]++;pre[y]++;
   if(y==chosen[orbit]&&!example[orbit]){
    printf("sample %d ",orbit);hexrow(x);printf(" %x%x ",word.first,word.second);hexrow(y);puts("");
    example[orbit]=true;
   }
  }
 }while(next_permutation(x.begin(),x.end()));
 assert(pre.size()==6912);
 for(auto &[y,n]:pre){assert(n>=2&&n<=6);hist[n]++;}
 for(int i=0;i<24;i++){assert(example[i]);printf("forced %d %d\n",i,incoming[i]);}
 for(int j=0;j<3;j++)printf("distance %d %d\n",j,distance[j]);
 for(auto &[d,n]:degree)printf("eligible_actions %d %d\n",d,n);
 for(auto &[d,n]:hist)printf("forced_predecessors %d %d\n",d,n);
}
