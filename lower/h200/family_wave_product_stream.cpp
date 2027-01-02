// Search every opening for a fixed start/middle pair. Probe the two
// required corners before forming any of the edge or colour products.
#define WAVE_STREAM
#include "family_wave_product_fast.cpp"
#include "family_wave_union.cpp"
struct EndRow{State y;string path;B f;};
static State triple[4096];
static State pullback(const string& w){
    State a=id;
    for(int i=11;i>=2;i-=3){
        auto& z=triple[hexDigit(w[i])+16*hexDigit(w[i+1])+256*hexDigit(w[i+2])];
        State b;
        for(int j=0;j<60;j++)b[j]=a[z[j]];
        a=b;
    }
    return moveState(moveState(a,hexDigit(w[1])^8),hexDigit(w[0])^8);
}
static U hashLane(const Lane& z){
    U v=0;for(int j=0;j<20;j+=2)v=(v<<3)+z[j];
    return (v*2654435761u)>>16;
}
struct Finder{
    vector<vector<EndRow>> list;
    Names root;
    Lane selected[4]={wanted(0),wanted(1),wanted(2),wanted(3)};
    array<set<Key>,4> states;
    int width;
    L hits=0,probe=0;
    explicit Finder(const Input& q,const vector<string>& tails,int count=2):
        list(65536),root(reps(q.root)),width(count){
        for(auto& w:tails)for(int f=0;f<12;f++){
            State y=back(goal[f],w);
            check(canonical(centres(y))==canonical(centres(q.mid)),"end colours");
            list[hashLane(laneAt(y))].push_back({y,w,B(f)});
        }
    }
    void run(const string& w,ostream& out){
        State t=pullback(w);
        for(int c=0;c<width;c++){
            Lane mid;
            for(int j=0;j<24;j++)mid[t[j]]=selected[c][j];
            for(auto& r:list[hashLane(mid)]){
                probe++;
                if(r.y[t[root[0]]]!=36||r.y[t[root[1]]]!=37||
                    !equal(mid.begin(),mid.end(),r.y.begin()))continue;
                State x;
                for(int j=0;j<60;j++)x[j]=r.y[t[j]];
                Row edges{};copy_n(x.begin()+24,12,edges.begin());
                states[c].insert(entry(bin(x,root),edges));hits++;
                out<<c<<'\t'<<w<<'\t'<<(r.path.empty()?"-":r.path)<<'\t'<<int(r.f)<<'\t'<<raw(x)<<'\n';
            }
        }
    }
};
#ifndef WAVE_SURVIVORS
int main(int argc,char** argv)try{
    check(argc==4,"queries row output");
    setup();labels();tables();
    for(int i=0;i<4096;i++)triple[i]=back(id,word(i,3));
    auto t=Clock::now();
    auto qs=names::inputs(argv[1]);auto& q=qs.at(stoul(argv[2]));
    auto tails=match(q.mid,solved,"",true);
    Finder search(q,tails);
    Side b;b.collect<true,false>(rankOf(q.mid),-1,0,0,6);
    double prep=ms(t),total=0,select=0;
    ofstream out(argv[3]);
    L setups=0;U openings=0;
    for(int i=0;i<16;i++)for(int j=0;j<16;j++)if(allowTurn[i][j]){
        string first{hexes[i],hexes[j]};
        auto start=Clock::now();
        auto a=match(q.root,q.mid,first,false,&b);
        total+=ms(start);start=Clock::now();
        for(auto& w:a)search.run(w,out);
        select+=ms(start);setups+=a.size();openings++;
        cout<<"opening "<<first<<" setups "<<a.size()<<" total "<<setups<<" hits "<<search.hits
            <<" ms "<<ms(t)<<endl;
    }
    out.close();check(bool(out)&&openings==208,"stream");
    auto& s=search.states;
    L both=0;for(auto& k:s[0])both+=s[1].count(k);
    cout<<"total "<<setups<<" finishes "<<tails.size()<<" paths "<<setups*tails.size()
        <<" probes "<<search.probe<<" hit_paths "<<search.hits<<" first "<<s[0].size()
        <<" second "<<s[1].size()<<" both "<<both<<" prep_ms "<<prep<<" gen_ms "<<total
        <<" select_ms "<<select<<" elapsed_ms "<<ms(t)<<endl;
    return 0;
}catch(exception& e){cerr<<e.what()<<endl;return 1;}
#endif
