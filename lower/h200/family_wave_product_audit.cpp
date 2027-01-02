// Read emitted solutions independently of rank tables, hashing and corner IDs.
#define FAMILY_WAVE_LIBRARY
#include "family_wave_check.cpp"
#define FAMILY_NAMES_LIBRARY
#include "family_wave_names.cpp"
#include <map>
int main(int argc,char** argv)try{
    require(argc==5);names::init();
    auto queries=names::inputs(argv[1]);auto& q=queries.at(stoul(argv[2]));
    ifstream tables(argv[3],ios::binary),input(argv[4]);
    Model<60> a;Model<72> b;Projection p;B normal[256];
    load(tables,a);load(tables,b);load(tables,p);load(tables,normal);require(tables.peek()==EOF);
    a.validate();b.validate();
    for(auto& f:b.goals)for(auto c:f)require(c<8);
    for(auto i:p.corner)require(i<72);
    for(auto i:p.centre)require(i<72);
    for(auto& v:p.edge)for(B z:v)require(z<72);
    for(int i=0;i<12;i++)require(p.project(b.goals[i])==a.goals[i]&&a.goals[i]==names::goal[i]);
    auto t=names::Clock::now();
    int lane,f;string u,v,s;
    map<Row<36>,unsigned> covered;
    unsigned rows=0;
    auto first=find(q.root.begin()+36,q.root.end(),36)-q.root.begin();
    auto second=find(q.root.begin()+36,q.root.end(),37)-q.root.begin();
    while(input>>lane){
        require(bool(input>>u>>v>>f>>s)&&lane>=0&&lane<4&&u.size()==14&&v.size()<=9&&f>=0&&f<12);
        string w;
        for(auto& half:{u,v})if(half!="-"){
            int last=-1;
            for(char ch:half){
                B m=names::hexDigit(ch);require(last<0||normal[16*last+m]);w+=char(m);last=m;
            }
        }
        auto y=a.start(f,w);
        require(names::raw(y)==s&&p.project(b.start(f,w))==y&&y[first]==36&&y[second]==37);
        auto target=lane?applyMove(a.goals[0],a.moves[lane-1]):a.goals[0];
        require(equal(y.begin(),y.begin()+24,target.begin()));
        Row<36> body;copy_n(y.begin()+24,36,body.begin());covered[body]|=1u<<lane;
        for(int side:{0,1})require(shape(y,side)==shape(q.root,side));
        for(int j=0;j<14;j++)y=applyMove(y,a.moves[B(w[j])]);
        for(int side:{0,1})require(shape(y,side)==shape(q.mid,side));
        rows++;
    }
    require(input.eof()&&rows>0);
    unsigned masks[16]{};
    for(auto& [body,m]:covered)for(int j:{1,2,4,8,3,7,15})masks[j]+=(m&j)==unsigned(j);
    cout<<"paths "<<rows<<" first "<<masks[1]<<" second "<<masks[2]<<" both "<<masks[3]
        <<" third "<<masks[4]<<" three "<<masks[7]<<" fourth "<<masks[8]<<" four "<<masks[15]
        <<" audit_ms "<<names::ms(t)<<endl;
    return 0;
}catch(exception& e){cerr<<e.what()<<endl;return 1;}
