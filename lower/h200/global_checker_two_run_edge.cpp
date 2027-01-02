#include <set>
// Include jan1-cover, feed input2.txt. Only evaluate requested edge rows.
#define EXTRA_TESTS
#include "capacity.cpp"
int main(int argc,char**argv){
 read_input();
 for(int s=0;s<2;s++){
  set<Row> pairs;
  for(auto x:tail[s])for(auto y:tail[1-s])pairs.insert(mul(x.back,y.back));
  assert(pairs.size()==81*81);
 }
 U h[2][81][12]={};
 U H[]={1,8,48,288,1728,9896,51808,220111,480467,166276,2457,32};
 for(int s=0;s<2;s++){
  U sum[12]={};
  for(int t=0;t<81;t++)for(int k=0;k<=11;k++){
   if(k)cin>>h[s][t][k];else h[s][t][k]=(t==0);
   sum[k]+=h[s][t][k];
  }
  assert(cin&&equal(sum,sum+12,H));
 }
 // Retain every opening depth, ending on the side opposite the first run.
 vector<array<int,32>> adj(N);
 for(int i=0;i<N;i++)for(int a=0;a<4;a++)for(int m=0;m<8;m++){
  int j=locate(mul(rep[i],layer[a][m]));
  adj[i][8*a+m]=4*(j/48)+act[j%48].axis[a];
 }
 vector<array<array<U,13>,2>> pre(N);
 vector<U> old(4*N),last(4*N),now(4*N);
 fill_n(last.begin(),4,1);
 pre[0][0][0]=pre[0][1][0]=1;
 U prev=0,count=1;
 for(int p=1;p<=12;p++){
  U total=0;
  for(int i=0;i<N;i++){
   U v[4]={},sum=0;
   for(int a=0;a<4;a++){
    for(int m=0;m<8;m++){
     int j=adj[i][8*a+m];
     if(m<4)pre[i][1-m/2][p]+=last[j];
     v[a]+=(m<4?last:old)[j];
    }
    sum+=v[a];
   }
   for(int a=0;a<4;a++)now[4*i+a]=sum-v[a];
   total+=mass[i]*(pre[i][0][p]+pre[i][1][p]);
  }
  U n=p==1?8:p==2?96:12*(prev+count);
  assert(total==2*n);prev=count;count=n;
  old.swap(last);last.swap(now);
 }
 for(int z=1;z<argc;z++){
  int id=stoi(argv[z]);assert(0<=id&&id<N);
  Big intervals[12][12]={},bySide[2][12][12]={};
  Big supply[13]={}; vector<pair<U,U>> offers,paired;
  for(int s=0;s<2;s++)for(int b=0;b<81;b++)for(int a=0;a<81;a++){
   int j=locate(mul(mul(rep[id],tail[1-s][b].back),tail[s][a].back));
   auto &w=pre[j/48][s^act[j%48].flip];
   U ball[24]={};
   for(int i=0;i<=11;i++)for(int k=0;k<=11;k++)
    ball[i+k]+=h[s][a][i]*h[1-s][b][k];
   // After absorption, the first run may grow by 12-p. The last
   // run never grows. Each normalized route fits an interval of splits.
   for(int p=0;p<=12;p++)if(w[p])
    for(int i=0;i<=11;i++)if(h[s][a][i])
     for(int k=0;k<=min(11,23-p-i);k++)
     {
      Big v=Big(w[p])*h[s][a][i]*h[1-s][b][k];
      intervals[max(0,p+i-12)][11-k]+=v;
      bySide[s][max(0,p+i-12)][11-k]+=v;
     }
   partial_sum(ball,ball+24,ball);
   if(w[12]){
    U v=0;
    for(int i=0;i<=6;i++)for(int k=0;k<=6;k++)if(i+k<=11)v+=h[s][a][i]*h[1-s][b][k];
    paired.push_back({v,w[12]});
   }
   if(w[12])offers.push_back({ball[11],w[12]});
   for(int p=0;p<=12;p++)supply[p]+=Big(w[p])*ball[23-p];
  }
  Big values[4096]={},best[13]={};
  int arg[13]={},pass[13]={};
  const Big population=Big(11520)*369600*369600;
  for(int mask=1;mask<4096;mask++){
   int count=__builtin_popcount(mask);
   for(int l=0;l<12;l++)for(int r=l;r<12;r++)
    if((mask>>l)&((1<<(r-l+1))-1))values[mask]+=intervals[l][r];
   if(values[mask]>best[count])best[count]=values[mask],arg[count]=mask;
   if(values[mask]>=population)pass[count]++;
  }
  assert(values[4095]==accumulate(supply,supply+13,Big(0)));
  for(int k=1;k<=12;k++){
   cout<<"menu "<<id<<" "<<k<<" "<<arg[k]<<" "<<dec(best[k])<<" "<<pass[k]<<"\n";
   if(pass[k])break;
  }
  cout<<"pairs "<<id<<" "<<show(rep[id]);
  for(int mask:{48,80,96,160})cout<<" "<<dec(values[mask]);
  cout<<"\n";
  if(argc==2){
   for(int l=0;l<12;l++){
    cout<<"interval "<<l;
    for(int r=l;r<12;r++)cout<<" "<<dec(intervals[l][r]);
    cout<<"\n";
   }
  }
  // Remove cheapest-to-discard framed openings until the union
  // bound would drop below the edge population.
  sort(paired.begin(),paired.end());
  Big margin=values[96]>=population?values[96]-population:0;
  U keep=0,threshold=0;
  for(auto [v,q]:paired){
   U drop=v?min(q,U(margin/v)):q;
   margin-=Big(drop)*v;
   if(q>drop&&!threshold)threshold=v;
   keep+=q-drop;
  }
  if(values[96]>=population && keep){
   Big clipped=0;
   for(auto [v,q]:paired)clipped+=Big(min(v,threshold))*q;
   assert(clipped<=values[96]);
   Big base=values[96]-clipped;
   assert(base+Big(keep-1)*threshold<population && population<=base+Big(keep)*threshold);
   cout<<"paired-floor "<<id<<" "<<keep<<" "<<threshold<<" "<<dec(base)<<"\n";
  }
  Big sideBest=0;
  for(int s=0;s<2;s++){
   Big high=0;
   for(int a=0;a<12;a++){
    Big v=0;
    for(int l=0;l<=a;l++)for(int r=a;r<12;r++)v+=bySide[s][l][r];
    high=max(high,v);
   }
   cout<<"single-side "<<s<<" "<<dec(high)<<"\n";
   sideBest+=high;
  }
  cout<<"independent "<<id<<" "<<dec(sideBest)<<"\n";
  Big n=accumulate(supply,supply+12,Big(0));
  sort(offers.rbegin(),offers.rend());
  Big need=Big(11520)*369600*369600;
  U used=0,available=0,cut=0;
  for(auto [price,qty]:offers){
   available+=qty;
   if(n<need&&price){
    U take=min(qty,U((need-n+price-1)/price));
    cut=price;used+=take;need-=min(need-n,Big(take)*price);
   }
  }
  Big excess=0;for(auto [v,q]:offers)if(v>cut)excess+=Big(v-cut)*q;
  if(used)assert(n+excess+Big(used-1)*cut<Big(11520)*369600*369600);
  cout<<cut<<" "<<dec(excess)<<" ";
  cout<<used<<"/"<<available<<" "<<id<<" "<<show(rep[id])<<" "<<dec(n)<<" "<<dec(n+supply[12])<<" "<<double(n+supply[12])/(11520.*369600*369600)<<"\n";
 }
}
