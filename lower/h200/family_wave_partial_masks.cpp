// Exact partial-mask union for the existing packed-panel grouping.
// CPU-only prototype. Each key is local to one lane, so lanes are not added
// together as globally distinct positions.
#define WAVE_PIPELINE
#include "family_wave_device.cu"
#include <map>
#include <fstream>
#include <iostream>
#include <thread>
#include <condition_variable>
using namespace wavegpu;
using Holes=std::vector<UInt>;
using Ledger=std::map<Word,Holes>;
Holes missing(const Group& g,UInt begin,UInt end){
 const auto& t=g.t;UInt f=t.face[g.lane],first=NC,second=NC,ten=NC,tr=0,count=0;
 for(UInt j=begin;j<end;){
  UInt c,bits=g.next(j,end,c);
  if(bits&1)return {};
  if(bits==16){if(first==NC)first=c;else if(second==NC)second=c;count++;}
  for(UInt b=2;b<=8;b*=2)if(bits&b){ten=g.corner(f,b,c);tr=g.shift(f,b);count++;}
 }
 check(count>0);
 UInt lo=0,hi=32;
 if(ten==NC){check(first<NC);UInt d=t.prod[t.inv[second==NC?first:second]][first];
  lo=t.off[d];hi=t.off[d+1];}
 Holes out;
 for(UInt h=lo;h<hi;h++){
  UInt z=ten==NC?t.keep[h]:t.tail[h];
  UInt x=t.prod[ten==NC?first:ten][z/81],r=t.diff[z%81][t.diff[0][tr]];
  bool good=false;
  for(UInt j=begin;j<end&&!good;){
   UInt c,bits=g.next(j,end,c);
   if(bits==16)good=t.cost[81*t.prod[t.inv[c]][x]+r]<=9;
   for(UInt b=2;b<=8;b*=2)if(bits&b){
    UInt y=t.prod[t.inv[g.corner(f,b,c)]][x];
    good|=t.cost[81*y+t.diff[r][g.shift(f,b)]]<=10;
   }
  }
  if(!good)out.push_back(81*x+r);
 }
 std::sort(out.begin(),out.end());
 check(std::adjacent_find(out.begin(),out.end())==out.end());
 check(out.size()==g.misses(begin,end));return out;
}
struct Batch { std::array<Ledger,4> lane; std::array<std::map<Word,UInt>,4> best; uint64_t groups=0,holes=0; };
Batch produce(const Tables& t,const std::vector<SourceRow>& src,int start,int size,int edge){
 Batch b;
 std::vector<std::pair<Word,UInt>> pairs(size);
 std::vector<Word> keys(size);std::vector<UInt> ids(size);
 for(UInt lane=0;lane<2;lane++){
  for(int j=0;j<size;j++)pairs[j]={project(t,src[start+j].v,lane),UInt(start+j)};
  std::sort(pairs.begin(),pairs.end());
  for(int j=0;j<size;j++){keys[j]=pairs[j].first;ids[j]=pairs[j].second;}
  Group g{t,src.data(),keys.data(),ids.data(),lane,UInt(size)};
  for(UInt j=0;j<UInt(size);){
   UInt end=j+1;while(end<UInt(size)&&(keys[end]>>14)==(keys[j]>>14))end++;
   auto v=missing(g,j,end);b.holes+=v.size();b.groups++;
   check(b.lane[2*edge+lane].emplace(keys[j]>>14,std::move(v)).second);j=end;
  }
 }
 return b;
}
void consume(Batch& dst,Batch& src){
 for(int lane=0;lane<4;lane++)for(auto& [k,v]:src.lane[lane]){
  auto [it,fresh]=dst.lane[lane].try_emplace(k);
  auto [bi,bnew]=dst.best[lane].try_emplace(k,UInt(v.size()));
  if(!bnew)bi->second=std::min(bi->second,UInt(v.size()));
  if(fresh)it->second=std::move(v);
  else{
   Holes both;std::set_intersection(it->second.begin(),it->second.end(),v.begin(),v.end(),std::back_inserter(both));
   it->second.swap(both);
  }
 }
}
struct Stats{double gen=0,merge=0,wall=0;Batch result;};
#ifndef WAVE_TARGET_UNION_LIBRARY
int main(int argc,char**argv)try{
 check(argc==5||argc==6);int n=std::stoi(argv[4]);check(n>0&&n<=8192&&n%4==0);
 uint64_t offset=argc==6?std::stoull(argv[5]):0;double setup=sec();
 auto tables=load<Tables>(argv[1]);check(tables.size()==1);const Tables& t=tables[0];
 // Read only the small prefix used by this pilot.
 std::vector<SourceRow> src(2*n);
 {std::ifstream f(argv[2],std::ios::binary);f.seekg(offset*sizeof(SourceRow));check(bool(f.read((char*)src.data(),n*sizeof(SourceRow))));}
 {std::ifstream f(argv[3],std::ios::binary);f.seekg(offset*sizeof(SourceRow));check(bool(f.read((char*)(src.data()+n),n*sizeof(SourceRow))));}
 std::cout<<"setup_s "<<sec()-setup<<" offset "<<offset<<std::endl;
 // Four real panels with intentional repeated and overlapping slices.
 auto make=[&](int i){int starts[]={0,n/4,n,n+n/4};return produce(t,src,starts[i],n/2,i/2);};
 auto run=[&](bool parallel){
  Stats s;double start=sec();
  auto add=[&](Batch& b){double z=sec();consume(s.result,b);s.merge+=sec()-z;};
  if(!parallel)for(int i=0;i<4;i++){double z=sec();auto b=make(i);s.gen+=sec()-z;add(b);}
  else{
   std::mutex m;std::condition_variable cv;Batch slot;bool ready=false,done=false;std::exception_ptr error;
   std::thread producer([&]{try{for(int i=0;i<4;i++){
    double z=sec();auto b=make(i);s.gen+=sec()-z;
    std::unique_lock<std::mutex> l(m);cv.wait(l,[&]{return !ready;});
    slot=std::move(b);ready=true;l.unlock();cv.notify_all();
   }}catch(...){std::lock_guard<std::mutex> l(m);error=std::current_exception();}
   {std::lock_guard<std::mutex> l(m);done=true;}cv.notify_all();});
   for(;;){std::unique_lock<std::mutex> l(m);cv.wait(l,[&]{return ready||done;});
    if(!ready)break;auto b=std::move(slot);ready=false;l.unlock();cv.notify_all();add(b);}
   producer.join();if(error)std::rethrow_exception(error);
  }
  s.wall=sec()-start;return s;
 };
 auto b=run(true),a=run(false);
 check(a.result.lane==b.result.lane);
 // An independent single-pass union on the same raw source slices.
 Batch direct=produce(t,src,0,3*n/4,0);auto right=produce(t,src,n,3*n/4,1);consume(direct,right);
 check(direct.lane==b.result.lane);
 auto show=[](const char* name,const Stats& s){
  std::cout<<name<<" wall_s "<<s.wall<<" generation_s "<<s.gen<<" merge_s "<<s.merge;
  for(int l=0;l<4;l++){uint64_t holes=0,complete=0,bestholes=0,bestcomplete=0;
   for(auto& [k,v]:s.result.lane[l]){holes+=v.size();complete+=v.empty();}
   for(auto [k,h]:s.result.best[l]){bestholes+=h;bestcomplete+=h==0;}
   std::cout<<" lane "<<l<<" keys "<<s.result.lane[l].size()<<" holes "<<holes
            <<" covered "<<s.result.lane[l].size()*933120ULL-holes<<" complete "<<complete
            <<" best_single_complete "<<bestcomplete<<" union_gain "<<(bestholes-holes);
  }std::cout<<std::endl;
 };
 show("serial",a);show("pipeline",b);std::cout<<"equal 1 direct_union_equal 1 speedup "<<a.wall/b.wall<<std::endl;
}catch(const std::exception& e){std::cerr<<e.what()<<std::endl;return 1;}

#endif
