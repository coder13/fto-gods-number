// Profile the lifted ball after projecting away corners.
#include "fto_single_target_library.inc"
using namespace exact;
struct Projected {
 L centre;Sites site;B depth;
 bool operator<(const Projected& b)const{
  return tie(centre,site,depth)<tie(b.centre,b.site,b.depth);
 }
};
int main()try{
 base=8;ltail=rtail=0;threads=2;exact::reduce=true;compareAll=false;
 load();fillBall();
 array<L,9> groups{},rows{},extra{},maxmult{};
 L coloured=0,total=0,projected=0;
 vector<Projected> tmp;
 for(U e=0;e<N;e++){
  tmp.clear();for(auto &x:ball[e])tmp.push_back({x.row&MASK,x.site,B(x.word>>60)});
  sort(tmp.begin(),tmp.end());total+=tmp.size();
  L last=~0ULL;
  for(size_t i=0;i<tmp.size();){
   size_t j=i+1;while(j<tmp.size()&&tmp[j].centre==tmp[i].centre&&tmp[j].site==tmp[i].site)j++;
   U d=tmp[i].depth;check(d<=8,"depth");
   groups[d]++;rows[d]+=j-i;extra[d]+=j-i-1;maxmult[d]=max(maxmult[d],L(j-i));
   if(tmp[i].centre!=last){coloured++;last=tmp[i].centre;}
   projected++;i=j;
  }
 }
 check(accumulate(rows.begin(),rows.end(),L(0))==total,"row mass");
 cout<<"profile_total "<<total<<" "<<projected<<" "<<coloured<<endl;
 for(U d=0;d<=8;d++)cout<<"profile_depth "<<d<<" "<<rows[d]<<" "<<groups[d]<<" "
  <<extra[d]<<" "<<maxmult[d]<<endl;
 cout<<"profile_seconds "<<seconds()<<endl;
 return 0;
}catch(const exception&e){cerr<<"failed: "<<e.what()<<endl;return 1;}
