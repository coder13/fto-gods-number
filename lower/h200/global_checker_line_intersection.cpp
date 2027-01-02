// A prescribed free half determines the complementary line once a route is fixed.
#define main bench_main
#include "global_checker_corner_palette_bench.cpp"
#undef main
#include <map>
#include <cassert>
using namespace std;
vector<S> goals;
map<string,string> lines;
uint64_t visits, arrivals;
int route[24];
string freepart(const S& s){
 string v((char*)s.data(),24);
 for(int j:jointSites)v+=char(s[j]);
 return v;
}
string hexbytes(const string& v){
 string out;for(unsigned char c:v){out+="0123456789abcdef"[c/16];out+="0123456789abcdef"[c%16];}return out;
}
void dfsline(const S& s,int ci,int last,int n,int r){
 if(++visits>40000000)throw runtime_error("node cap");
 int h=joint_h(s,ci,false);
 if(h>r)return;
 if(!h){
    int count=0;
    for(auto x:goals)if(freepart(x)==freepart(s)){
       count++;arrivals++;string w;
       for(int i=n;i-->0;)x=move_state(x,moves[route[i]^8]);
       for(int i=0;i<n;i++)w+="0123456789abcdef"[route[i]];
       string k((char*)x.data()+24,12);k.append((char*)x.data()+45,6);k.append((char*)x.data()+54,6);
       if(!lines.count(k)||lines[k].size()>w.size())lines[k]=w;
    }
    assert(count==1);
 }
 if(!r)return;
 for(int m=0;m<16;m++)if(last<0||allowMove[last*16+m]){
   route[n]=m;dfsline(move_state(s,moves[m]),cornerMoves[ci][m],m,n+1,r-1);
 }
}
int main(int argc,char**argv){
 string d=argv[1];int limit=stoi(argv[2]),samples=stoi(argv[3]);
 moves.resize(16);goals.resize(12);
 for(auto& x:moves)cin.read((char*)x.data(),60);
 for(auto& x:goals)cin.read((char*)x.data(),60);
 cin.read((char*)allowMove.data(),256);assert(cin);
 auto cr=read<array<uint8_t,24>>(d+"/corners.bin");
 for(int i=0;i<11520;i++)corners.emplace(string((char*)cr[i].data(),24),i);
 cornerMoves.resize(11520);
 for(int i=0;i<11520;i++)for(int m=0;m<16;m++){
    string v;for(int j=0;j<24;j++)v+=cr[i][moves[m][j]];
    cornerMoves[i][m]=corners.at(v);
 }
 jointSites={36,37,38,39,40,41,42,43,44,51,52,53};
 jointColours.fill(255);int c=0;for(int i:{36,37,38,41})jointColours[i]=c++;
 jointCS=read<uint16_t>(d+"/corner-sym-u16le.bin");
 jointDist=read<uint8_t>(d+"/distance-u8.bin");
 jointSP=read<array<uint8_t,12>>(d+"/palette-site-u8.bin");
 jointSC=read<array<uint8_t,4>>(d+"/palette-colour-u8.bin");
 jointRep.resize(11520);jointRID.assign(11520,-1);jointTies.resize(11520);
 vector<int> reps;
 for(int i=0;i<11520;i++){
    auto row=jointCS.begin()+i*288;jointRep[i]=*min_element(row,row+288);
    if(jointRep[i]==i){jointRID[i]=reps.size();reps.push_back(i);}
    for(int g=0;g<288;g++)if(row[g]==jointRep[i])jointTies[i].push_back(g);
 }
 array<int,12>a={0,0,0,1,1,1,2,2,2,3,3,3};int rank=0;vector<array<int,12>> pal;
 do{int code=0;for(int j=0;j<12;j++)code|=a[j]<<(2*j);rank24[code]=rank++;pal.push_back(a);}while(next_permutation(a.begin(),a.end()));
 vector<size_t> extreme;
 for(size_t i=0;i<jointDist.size();i++)if(jointDist[i]==11)extreme.push_back(i);
 assert(extreme.size()==44);
 for(int j=0;j<samples;j++){
    size_t q=extreme.at(j*44/samples);S x=goals[0];int ci=reps.at(q/369600);
    copy(cr[ci].begin(),cr[ci].end(),x.begin());
    for(int i=0;i<12;i++)x[jointSites[i]]=array<int,4>{36,37,38,41}[pal[q%369600][i]];
    assert(joint_h(x,ci,false)==11);
    lines.clear();visits=arrivals=0;
    auto start=chrono::steady_clock::now();dfsline(x,ci,-1,0,limit);
    cerr<<j<<" "<<visits<<" "<<arrivals<<" "<<lines.size()<<" "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
    cout<<j<<" "<<hexbytes(freepart(x))<<endl;
    for(auto& [k,w]:lines)cout<<hexbytes(k)<<" "<<w<<"\n";
 }
}
