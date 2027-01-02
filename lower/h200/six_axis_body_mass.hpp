// Enter inside mass. Work with original aligned m_B, before changing c.
struct Family {
 vector<uint16_t> classes;
 vector<E> row;
 vector<array<L,8>> weights;
 vector<int> seen;
 int stamp=0;
 L bodies[8]={},rows[8]={},units[8]={},groups=0;
 U code(E a){
  U n=0;
  for(int k=0;k<12;k++)n=(n<<2)|a[k];
  return n;
 }
 void setup(){
  // A4 acts freely by even color renamings on B rows.
  classes.resize(1<<24);
  E a{};int k=0;
  for(int i=0;i<12;i++)a[i]=i/3;
  do{
   if(classes[code(a)])continue;
   ++k;
   array<B,4> r={0,1,2,3};int added=0;
   do{
    int parity=0;for(int i=0;i<4;i++)for(int j=0;j<i;j++)parity^=r[i]>r[j];
    if(parity)continue;
    E x;for(int i=0;i<12;i++)x[i]=r[a[i]];
    auto& cell=classes[code(x)];
    ck(cell==0,"label overlap");cell=k;added++;
   }while(next_permutation(r.begin(),r.end()));
   ck(added==12,"free labels");
  }while(next_permutation(a.begin(),a.end()));
  ck(k==30800,"all B rows");
  seen.resize(k+1);
  map<U,vector<int>> by;
  set<E> distinct;
  for(int i=0;i<11520;i++){
   E v=colors(prod(sol,H[0].core[i]),Bset);
   ck(distinct.insert(v).second,"B rows not injective");
   by[classes[code(v)]].push_back(i);
  }
  for(auto& [which,cs]:by){
   ck(which&&cs.size()==12,"label closure");
   row.push_back(colors(prod(sol,H[0].core[cs.front()]),Bset));
   array<L,8> w{};
   for(int c:cs)for(int d=0;d<=maxd;d++)
    for(int i=0;i<=11;i++)for(int j=0;j<=11&&d+i+j<=23;j++)
     w[d]+=L(H[0].hist[c][i])*H[1].total[j];
   weights.push_back(w);
  }
  ck(row.size()==960,"color rows");
  for(int d=0;d<=maxd;d++){
   L sum=0;for(auto& w:weights)sum+=w[d];
   ck(sum==raw[d],"raw mass");
  }
  cout<<"B label classes "<<k<<" first-factor classes "<<by.size()<<endl;
 }
 void enter(U mult){++stamp;groups+=mult;}
 void add(E v,U d,L h,U mult){
  L selected=0;
  for(int k=0;k<960;k++){
   U which=classes[code(product(row[k],v))];
   if(seen[which]==stamp)continue;
   seen[which]=stamp;
   selected+=weights[k][d];units[d]+=mult;
  }
  bodies[d]+=mult*((selected+h-1)/h);
  rows[d]+=mult*selected;
 }
 void report(){
  cout<<"edge and A groups "<<groups<<endl;
  L n=0,m=0;
  for(int i=0;i<=maxd;i++){
   n+=bodies[i];m+=rows[i];
   cout<<"body depth "<<i<<" label cells "<<units[i]<<" bodies "<<bodies[i]<<" cumulative "<<n<<" positions "<<m<<endl;
  }
 }
} family;
