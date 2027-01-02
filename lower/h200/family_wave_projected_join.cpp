// Bounded 11+12-style centre/body join, reusing the lifted single-target graph.
// The generated library is the pinned single_target.cpp without its final main.
#include "fto_single_target_library.inc"
using namespace exact;

State invert(const State& p){
 State q;for(int i=0;i<60;i++)q[p[i]]=i;return q;
}
State initial(const Proof& p,const State& midpoint){
 State x=mul(invert(col[p.tie]),mul(midpoint,invert(pos[p.tie])));
 x=mul(invert(col[p.g]),mul(x,invert(pos[p.g])));
 return mul(x,invert(lifted(p.word)));
}
void writeproof(ostream& out,const Proof&p){
 out<<" "<<U(p.v)<<" "<<p.g<<" "<<p.tie<<" "<<(p.word>>60)<<" "<<(p.word&wordmask);
}
struct LeftRow{L centres;Proof proof;};
int main(int argc,char**argv)try{
 check(argc==8,"usage base left right buckets row-cap pair-cap sample-bits");
 base=stoul(argv[1]);ltail=stoul(argv[2]);rtail=stoul(argv[3]);
 U wanted=stoul(argv[4]);L cap=stoull(argv[5]),paircap=stoull(argv[6]);
 U bits=stoul(argv[7]);check(bits<=8,"sample bits");
 auto sampled=[&](L x){x^=x>>30;x*=0xbf58476d1ce4e5b9ULL;x^=x>>27;
  x*=0x94d049bb133111ebULL;x^=x>>31;return (x&((1ULL<<bits)-1))==0;};
 check(base<=8&&ltail<=3&&rtail<=4&&max(ltail,rtail)<=base+1&&wanted>0&&wanted<=32,
       "bounded configuration");
 threads=2;exact::reduce=true;compareAll=false;
 load();fillBall();predict();
 ifstream maps("corner-maps");vector<array<S,C>> inverse_pose(variants.size());
 for(auto& row:inverse_pose)read(maps,row);
 check(maps.peek()==EOF,"corner maps");
 vector<U> eligible;
 L free=0,within=0;
 for(U f=0;f<N;f++)if(orderH[f]==1&&builds[f]&&probes[f]){
  free++;
  if(builds[f]<=(cap<<bits)&&probes[f]<=(cap<<bits)){within++;eligible.push_back(f);}
 }
 // Fixed permutation of eligible IDs, independent of measured hits.
 auto mix=[](U x){x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;return x^(x>>16);};
 sort(eligible.begin(),eligible.end(),[&](U a,U b){return pair<U,U>{mix(a),a}<pair<U,U>{mix(b),b};});
 if(variants.size()==1&&original==solved){eligible={edgeOf(solved)};}
 ofstream out("matches.tsv"),report("buckets.tsv");check(bool(out)&&bool(report),"output");
 unordered_set<S> found;L totalpairs=0;
 report<<"bucket\tleft_declared\tright_declared\tleft_rows\tstored_left\tright_rows\tcentre_pairs\tnew_corners\ttruncated\n";
 U done=0;
 for(U f:eligible){
  if(done>=wanted||totalpairs>=paircap)break;
  vector<LeftRow> table;table.reserve(min(cap,(builds[f]>>bits)+1024));L nl=0;
  for(auto inc:incidence[f])if(leftCounts[inc.src])
   rows<true>(f,inc,[&](L key,auto proof){nl++;if(sampled(key&MASK)){
    check(table.size()<cap,"sample table cap");table.push_back({key&MASK,proof()});}return false;});
  check(nl==builds[f],"left rows");
  sort(table.begin(),table.end(),[](const LeftRow&a,const LeftRow&b){return a.centres<b.centres;});
  L nr=0,pairs=0,added=0;bool truncated=false;
  rows<false>(f,{f,0,0},[&](L key,auto witness){
   nr++;L centre=key&MASK;if(!sampled(centre))return false;
   auto it=lower_bound(table.begin(),table.end(),centre,
       [](const LeftRow&a,L b){return a.centres<b;});
   for(;it!=table.end()&&it->centres==centre;++it){
    if(totalpairs==paircap){truncated=true;return true;}
    totalpairs++;pairs++;
    Proof l=it->proof,r=witness();
    State mid=direct(r,false),candidate=initial(l,mid);
    check(equal(candidate.begin()+24,candidate.end(),variants[l.v].t.begin()+24),
          "projected body alignment");
    S vc=cornerId.at(cornerCode(candidate)),oc=inverse_pose[l.v][vc];
    check(oc<C,"inverse corner pose");
    // The Python verifier reconstructs and physically replays both paths.
    if(!found.insert(oc).second)continue;
    added++;out<<oc<<" "<<f;writeproof(out,l);writeproof(out,r);out<<"\n";
   }
   return false;
  });
  report<<f<<"\t"<<builds[f]<<"\t"<<probes[f]<<"\t"<<nl<<"\t"<<table.size()<<"\t"<<nr<<"\t"
        <<pairs<<"\t"<<added<<"\t"<<truncated<<"\n";
  done++;
 }
 cout<<"sample "<<free<<" "<<within<<" "<<done<<" "<<totalpairs<<" "<<found.size()<<" "<<seconds()<<endl;
 return 0;
}catch(const exception&e){cerr<<"failed: "<<e.what()<<endl;return 1;}
