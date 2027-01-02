// Independent count of body meetings using a sorted half inventory.
// No word reconstruction or hash table is used.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using Body=array<unsigned char,36>;
int perm[16][36];
const int opposite[8]={7,6,3,2,5,4,1,0};
bool allowed(int a,int b) {
 int x=a%8,y=b%8;
 return x!=y && !(opposite[x]==y && x>y);
}
Body turn(const Body& b,int m) {
 Body q;for(int j=0;j<36;j++)q[j]=b[perm[m][j]];return q;
}
void list_left(const Body& b,int last,int d,int limit,vector<Body>& out) {
 out.push_back(b);if(d==limit)return;
 for(int m=0;m<16;m++)if(last<0||allowed(last,m))
  list_left(turn(b,m),m,d+1,limit,out);
}
uint64_t count_right(const Body& b,int last,int d,int limit,const vector<Body>& left) {
 auto range=equal_range(left.begin(),left.end(),b);
 uint64_t n=range.second-range.first;if(d==limit)return n;
 for(int m=0;m<16;m++)if(last<0||allowed(last,m))
  n+=count_right(turn(b,m),m,d+1,limit,left);
 return n;
}
int main(){
 int d;cin>>d;if(d<0||d>5)return 1;
 for(auto& row:perm)for(auto& x:row){cin>>x;if(x<0||x>=36)return 2;}
 int a;for(int i=0;i<16;i++)for(int j=0;j<16;j++){
  cin>>a;if(bool(a)!=allowed(i,j))return 3;
 }
 Body target,goals[12];for(auto& x:target){cin>>a;x=a;}
 for(auto& b:goals)for(auto& x:b){cin>>a;x=a;}
 if(!cin)return 4;
 vector<Body> left;list_left(target,-1,0,d,left);sort(left.begin(),left.end());
 for(int f=0;f<12;f++)cout<<count_right(goals[f],-1,0,d,left)<<"\n";
}
