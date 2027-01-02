// Distances in the labelled checkerboard action, then project to named colors.
#include <map>
#include <queue>
struct TerminalPrices {
 struct Entry{X perm; array<int,12> hist{};};
 vector<Entry> projected;
 using T=array<int,8>;
 TerminalPrices(P (&mv)[16],int (&faces)[4],X sites){
   bool trit[60]={};for(int i=24;i<36;i++)trit[i]=true;
   for(int f:faces)for(int j=0;j<3;j++)trit[36+3*f+j]=true;
   P id; iota(id.begin(),id.end(),0);
   vector<P> elements[2];
   vector<T> transitions[2];
   for(int u:{0,1}){
     map<P,int> ix{{id,0}};auto& perms=elements[u];perms.push_back(id);
     for(int i=0;i<int(perms.size());i++){
       T row;int m=0;
       for(int f:faces)for(int t:{f,f+8}){
         P p=id;
         for(int j=0;j<60;j++){
           assert(trit[mv[t][j]]==trit[j]);
           if(trit[j]==u)p[j]=perms[i][mv[t][j]];
         }
         auto [it,fresh]=ix.emplace(p,int(perms.size()));
         if(fresh)perms.push_back(p);row[m++]=it->second;
       }
       transitions[u].push_back(row);
     }
   }
   int d0=elements[0].size(),d1=elements[1].size();
   assert(d0==11520&&d1==81);
   vector<int> dist(d0*d1,-1);dist[0]=0;vector<int> q={0};
   for(size_t i=0;i<q.size();i++){
     int c=q[i]/d1,t=q[i]%d1;
     for(int j=0;j<8;j++){
       int y=transitions[0][c][j]*d1+transitions[1][t][j];
       if(dist[y]<0){dist[y]=dist[q[i]]+1;q.push_back(y);}
     }
   }
   assert(q.size()==H);
   map<X,int> saved;array<int,12> hist{};
   for(int u=0;u<H;u++){
     X perm;
     for(int j=0;j<12;j++){
       int k=elements[0][u/d1][elements[1][u%d1][sites[j]]];
       perm[j]=find(sites.begin(),sites.end(),k)-sites.begin();
       assert(perm[j]<12);
     }
     int d=dist[u];assert(0<=d&&d<=11);
     auto [it,fresh]=saved.emplace(perm,int(projected.size()));
     if(fresh)projected.push_back(Entry{perm});
     projected[it->second].hist[d]++;hist[d]++;
   }
   array<int,12> ref={1,8,48,288,1728,9896,51808,220111,480467,166276,2457,32};
   assert(hist==ref);
   cerr<<"projected permutations "<<projected.size()<<"\n";
 }
 // Distances are invariant under inversion. Apply to the target to get inputs.
 array<Z,12> count(const X& target,const V& heads,const vector<int>& rank){
   array<Z,12> tally{};
   for(auto& e:projected){
     X x;for(int i=0;i<12;i++)x[i]=target[e.perm[i]];
     int j=rank[key(x)];assert(j>=0);
     for(int d=0;d<=11;d++)tally[d]+=e.hist[d]*heads[j];
   }
   return tally;
 }
};
