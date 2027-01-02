// All-edge search. Cache one representative per solution. Keep every
// path even if the representatives agree. Optional expansion is exact.
#define FAMILY_NAMES_LIBRARY
#include "family_wave_names.cpp"
using namespace names;
struct Path {string w;int row;};
using Batch=array<State,12>;
static State mapLabel[12];
static State back(State x,const string& w){
    for(auto i=w.rbegin();i!=w.rend();++i)x=moveState(x,hexDigit(*i)^8);
    return x;
}
static State expand(const State& x,int f){
    State y;
    for(int i=0;i<60;i++)y[i]=mapLabel[f][x[i]];
    return y;
}
static State table[4369];
static void build(){
    for(int f=0;f<12;f++){
        for(int i=0;i<60;i++)mapLabel[f][solved[i]]=goal[f][i];
        check(expand(solved,f)==goal[f],"inconsistent labels");
    }
    iota(table[0].begin(),table[0].end(),0);
    for(int k=1;k<4369;k++)table[k]=moveState(table[(k-1)/16],((k-1)%16)^8);
}
// A solution consists of prefix then suffix. Pulling the solved frame
// backwards starts with the suffix, then applies the shared prefix map.
static State chunks(State x,const string& suffix){
    for(int i=suffix.size();i;){
        int k=0;
        for(int j=0;j<3&&i;j++)k=16*k+1+hexDigit(suffix[--i]);
        State y;
        for(int j=0;j<60;j++)y[j]=x[table[k][j]];
        x=y;
    }
    return x;
}
struct Group {
    State pull;
    explicit Group(const string& prefix):pull(chunks(table[0],prefix)){}
    State operator()(const string& suffix)const{
        State x=chunks(solved,suffix);
        State y;
        for(int j=0;j<60;j++)y[j]=x[pull[j]];
        return y;
    }
};
int main(int argc,char** argv)try{
    check(argc==3,"queries hits");
    init();build();auto q=inputs(argv[1]);
    ifstream file(argv[2]);int id,f,ok;string s,x;
    vector<Path> paths;vector<int> frames;vector<string> states;
    while(file>>id){
        check(bool(file>>s>>f>>x>>ok)&&id>=0&&size_t(id)<q.size()&&0<=f&&f<12,"input");
        if(s=="-")s.clear();
        check(s.size()<=size_t(q[id].radius),"length");
        paths.push_back({s,id});frames.push_back(f);states.push_back(x);
    }
    check(file.eof()&&!paths.empty(),"missing paths");
    vector<Batch> all(paths.size()),expanded(paths.size());
    vector<State> representatives(paths.size()),single(paths.size()),triples(paths.size());
    vector<string> full;
    for(auto& p:paths)full.push_back(q[p.row].prefix+p.w);
    for(int trial=0;trial<4;trial++){
        auto start=Clock::now();
        for(size_t i=0;i<paths.size();i++){
            for(int j=0;j<12;j++)all[i][j]=back(goal[j],full[i]);
        }
        double baseline=ms(start);start=Clock::now();
        for(size_t i=0;i<paths.size();i++)single[i]=back(solved,full[i]);
        double one=ms(start);start=Clock::now();
        for(size_t i=0;i<paths.size();i++)triples[i]=chunks(solved,full[i]);
        double packed=ms(start);start=Clock::now();
        vector<Group> groups;groups.reserve(q.size());
        for(auto& u:q)groups.emplace_back(u.prefix);
        for(size_t i=0;i<paths.size();i++){
            auto& p=paths[i];representatives[i]=groups[p.row](p.w);
        }
        double shared=ms(start);start=Clock::now();
        for(size_t i=0;i<paths.size();i++)
            for(int j=0;j<12;j++)expanded[i][j]=expand(representatives[i],j);
        double materialize=ms(start);
        check(expanded==all&&single==representatives&&triples==single,"frame mismatch");
        for(size_t i=0;i<paths.size();i++)check(raw(all[i][frames[i]])==states[i],"wrong start");
        cout<<"queries "<<q.size()<<" paths "<<paths.size()<<" explicit_ms "<<baseline<<" one_ms "<<one
            <<" triple_ms "<<packed<<" grouped_ms "<<shared<<" expand_ms "<<materialize<<endl;
    }
    return 0;
}catch(exception& e){cerr<<e.what()<<endl;return 1;}
