// Multi-source reverse edge distances to a pair of checkerboard runs.
// Build with -I pointing to jan1-cover and supply input2.txt via stdin.
#define EXTRA_TESTS
#include "capacity.cpp"
int main(){
 read_input();
 vector<int> q,d(N,-1);
 auto push=[&](Row x,int k){int i=locate(x)/48;if(d[i]<0){q.push_back(i);d[i]=k;}};
 for(int s=0;s<2;s++)for(auto a:tail[s])for(auto b:tail[1-s])
   push(mul(b.back,a.back),0);
 for(size_t u=0;u<q.size();u++){
   int i=q[u];
   for(int j=0;j<4;j++)for(int k=0;k<4;k++)push(mul(rep[i],layer[j][k]),d[i]+1);
 }
 assert(q.size()==N);
 for(int j=0;j<=d[q.back()];j++){
    int n=0,w=0,free=0,first=-1;
    for(int i=0;i<N;i++)if(d[i]==j){n++;w+=mass[i];free+=mass[i]==48;if(first<0)first=i;}
    cout<<j<<" "<<n<<" "<<w<<" "<<free<<" "<<show(rep[first])<<"\n";
 }
 for(int s=0;s<2;s++){
   int lo[12],hi[12]={};fill_n(lo,12,11520);
   for(int a=0;a<81;a++){
      int n=a==0;
      for(int j=1;j<=11;j++){
        int v;cin>>v;n+=v;lo[j]=min(lo[j],n);hi[j]=max(hi[j],n);
      }
      assert(cin&&n==11520);
   }
   for(int j=6;j<=11;j++)cout<<"side "<<s<<" depth "<<j<<" "<<lo[j]<<" "<<hi[j]<<"\n";
 }
}
