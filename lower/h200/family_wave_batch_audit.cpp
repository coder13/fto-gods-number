// Independent whole-panel verifier. It trusts neither packed rank tables
// nor the search's symmetry or inverse-corner transport.
#define FAMILY_WAVE_LIBRARY
#include "family_wave_check.cpp"
#include <chrono>
#include <vector>
#include <sstream>
using namespace std;
static constexpr int C=11520;
static Row<24> corners[C];
static Row<60> pos[576],col[576];
static int letter(char c){
    if(c>='0'&&c<='9')return c-'0';
    if(c>='a'&&c<='f')return 10+c-'a';
    throw runtime_error("invalid turn");
}
static Row<60> parseBody(const string& s){
    Row<60> b{};
    require(s.size()==72);
    for(int j=0;j<36;j++)b[24+j]=letter(s[2*j])*16+letter(s[2*j+1]);
    return b;
}
struct Solution {B n;B m[23];};
static Row<60> image(const Row<60>& x,int g){
    Row<60> v;
    for(int i=0;i<60;i++)v[i]=col[g][x[pos[g][i]]];
    return v;
}
int main(int argc,char** argv)try{
    require(argc==7);
    auto t=chrono::steady_clock::now();
    ifstream models(argv[1],ios::binary),physical(argv[2],ios::binary);
    ifstream ledgers(argv[3]),queries(argv[4]),hits(argv[5]);
    int depth=stoi(argv[6]);require(depth>=0&&depth<=8);
    Model<60> a,ref;Model<72> b;
    Projection p;B allow[256];Row<60> solved;
    load(physical,a);load(physical,b);load(physical,p);load(physical,allow);
    require(physical.peek()==EOF);a.validate();b.validate();
    for(auto& f:b.goals)for(B v:f)require(v<8);
    for(auto i:p.corner)require(i<72);
    for(auto i:p.centre)require(i<72);
    for(auto& pair:p.edge)for(auto i:pair)require(i<72);
    for(int i=0;i<12;i++)require(p.project(b.goals[i])==a.goals[i]);
    load(models,solved);load(models,ref);load(models,corners);
    require(solved==a.goals[0]);
    for(int i=0;i<16;i++)require(ref.moves[i]==a.moves[i]);
    B forward[576][16],backward[576][16];
    for(int g=0;g<576;g++){
        load(models,pos[g]);load(models,col[g]);
        for(int i=0;i<60;i++)require(pos[g][i]<60&&col[g][i]<60);
        for(int m=0;m<16;m++){
            int k=0;
            while(k<16&&applyMove(pos[g],a.moves[k])!=applyMove(a.moves[m],pos[g]))k++;
            require(k<16);forward[g][m]=k;backward[g][k]=m;
        }
    }
    require(models.peek()==EOF);
    vector<Row<60>> roots,starts;
    vector<Solution> suffix;
    suffix.reserve(1448*C);
    string tag,key,s;
    while(ledgers>>tag>>key){
        require(tag=="FTO1");roots.push_back(parseBody(key));
        for(int i=0;i<C;i++){
            require(bool(ledgers>>s)&&s.size()<=23);
            Solution z{};
            if(s!="-")for(char c:s)z.m[z.n++]=letter(c);
            suffix.push_back(z);
        }
    }
    require(ledgers.eof()&&roots.size()==1448);
    while(getline(queries,s)){
        istringstream row(s);int h,n;
        require(bool(row>>key>>h>>n)&&n==0);
        starts.push_back(parseBody(key));
    }
    require(queries.eof()&&!starts.empty());
    vector<bool> seen(starts.size()*C);
    vector<int> sizes(starts.size());
    int i,k,r,g,h;unsigned count=0;
    while(hits>>i){
        require(bool(hits>>k>>r>>g>>h>>s));
        require(i>=0&&i<int(starts.size())&&k>=0&&k<C&&r>=0&&r<int(suffix.size()));
        require(g>=0&&g<576&&h>=0&&h<576&&!seen[i*C+k]);seen[i*C+k]=true;
        auto x=starts[i],z=roots[r/C];
        copy_n(corners[k].begin(),24,x.begin());copy_n(corners[r%C].begin(),24,z.begin());
        auto y=x;
        string path;
        if(s!="-")for(char m:s){
            B m0=letter(m);
            path+=char(m0);y=applyMove(y,a.moves[m0]);
        }
        require(int(path.size())<=depth);
        auto& end=suffix[r];int cut=max(0,int(end.n)+depth-23);
        for(int j=0;j<cut;j++)z=applyMove(z,a.moves[end.m[j]]);
        require(image(y,h)==image(z,g));
        for(int j=cut;j<end.n;j++){
            B m=backward[h][forward[g][end.m[j]]];
            path+=char(m);y=applyMove(y,a.moves[m]);
        }
        require(path.size()<=23);
        int f=find(begin(a.goals),std::end(a.goals),y)-begin(a.goals);
        require(f<12&&p.project(b.start(f,path))==x);
        count++;sizes[i]++;
    }
    require(hits.eof()&&count);
    cout<<"families "<<sizes.size()<<" checked "<<count<<" complete "<<std::count(sizes.begin(),sizes.end(),C)
        <<" min "<<*min_element(sizes.begin(),sizes.end())<<" max "<<*max_element(sizes.begin(),sizes.end())
        <<" seconds "<<chrono::duration<double>(chrono::steady_clock::now()-t).count()<<endl;
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
