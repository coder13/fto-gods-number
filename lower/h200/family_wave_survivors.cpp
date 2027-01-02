// Check every surviving named body for every corner with a different
// setup split. The edge transporter is forced by target and suffix.
#define WAVE_SURVIVORS
#include "family_wave_product_stream.cpp"
#include <memory>
struct Candidate {int target,f;State middle;string suffix;};
static L edgeCode12(const State& t){
    L v=0;
    for(int i=24;i<36;i++)v=16*v+(t[i]-24);
    return v;
}
struct Targets{
    vector<State> bodies;
    vector<set<Lane>> lanes;
    unordered_map<L,vector<Candidate>> bank;
    L matches=0,checked=0;
#ifdef WAVE_MARKERS
    // Each prepared target and finish fixes the entire setup on edges.
    // Test eight images before composing anything on the other sites.
    using Edge=array<B,12>;
    vector<Edge> four;
    vector<L> slots;
    static U slot(U x){return (x*2654435761u)>>11;}
    bool possible(U a,U b)const{
        auto& l=four[a&65535];auto& r=four[b&65535];
        auto& m=triple[(a>>16)&4095];auto& n=triple[(b>>16)&4095];
        U v=0;
        for(int i=0;i<8;i++)v=16*v+(n[r[m[l[i]]-24]]-24);
        U h=slot(v);
        return (slots[h>>6]>>(h&63))&1;
    }
#endif
    explicit Targets(const char* path,const vector<string>& tails){
        ifstream file(path);
        string hex;
        while(file>>hex)bodies.push_back(parseBody(hex));
        check(file.eof()&&!bodies.empty(),"target list");
        lanes.resize(bodies.size());
#ifdef WAVE_MARKERS
        four.resize(65536);slots.resize(1<<15);
        for(U k=0;k<four.size();k++)for(int i=0;i<12;i++)
            four[k][i]=turn[(k>>12)^8][triple[k&4095][i+24]];
#endif
        for(auto& s:tails)for(int f=0;f<12;f++){
            auto y=back(goal[f],s);
            State inverse{};
            for(int j=24;j<36;j++)inverse[y[j]]=j;
            for(int i=0;i<int(bodies.size());i++){
                State t{};
                for(int j=24;j<36;j++)t[j]=inverse[bodies[i][j]];
#ifdef WAVE_MARKERS
                U h=slot(edgeCode12(t)>>16);
                slots[h>>6]|=1ULL<<(h&63);
#endif
                bank[edgeCode12(t)].push_back({i,f,y,s});
            }
        }
    }
    void scan(const State& t,const string& p,ostream& out){
        auto it=bank.find(edgeCode12(t));
        if(it==bank.end())return;
        for(auto& rec:it->second){
            checked++;
            auto& target=bodies[rec.target];
            int j=24;for(;j<60&&rec.middle[t[j]]==target[j];j++);
            if(j<60)continue;
            State x=target;
            for(int k=0;k<24;k++)x[k]=rec.middle[t[k]];
            check(back(goal[rec.f],p+rec.suffix)==x,"solution");
            lanes[rec.target].insert(laneAt(x));matches++;
            out<<rec.target<<'\t'<<p<<'\t'<<(rec.suffix.empty()?"-":rec.suffix)<<'\t'
               <<rec.f<<'\t'<<raw(x)<<'\n';
        }
    }
};
// The 11,520 corner transitions track up to four starts at once.
// A path is expanded only if some finish could land on a selected row.
struct CornerGate {
    using Probe=array<Lane,4>;
    vector<array<uint16_t,16>> next;
    vector<B> good;
#ifdef WAVE_MARKERS
    Names source;
    State mid;
    array<uint16_t,65536> first;
    static U bit(B x,B y){
        auto index=[](B v){check(v==36||v==37||v==38||v==41,"palette index");return v==41?3:v-36;};
        return 1u<<(4*index(x)+index(y));
    }
#endif
    vector<uint16_t> pairs;
    CornerGate(const Input& q,const vector<string>& tails,int width){
        map<Lane,U> goals;
        for(auto& w:tails)for(auto& f:goal){
            auto y=back(f,w);
#ifdef WAVE_MARKERS
            auto pos=reps(y);
            goals[laneAt(y)]|=bit(q.mid[pos[0]],q.mid[pos[1]]);
#else
            goals[laneAt(y)]=1;
#endif
        }
        vector<Probe> poses{{wanted(0),wanted(1),wanted(2),wanted(3)}};
        map<Probe,U> index{{poses.front(),0}};
        for(U i=0;i<poses.size();i++){
            auto a=poses[i];
            U hit=0;
            for(int c=0;c<width;c++){
                auto it=goals.find(a[c]);
                if(it!=goals.end())hit|=it->second;
            }
            good.push_back(hit!=0);
            pairs.push_back(hit);
            array<uint16_t,16> row{};
            for(int m=0;m<16;m++){
                Probe z;
                for(int c=0;c<4;c++)for(int j=0;j<24;j++)z[c][j]=a[c][turn[m][j]];
                auto [it,fresh]=index.emplace(z,poses.size());
                if(fresh)poses.push_back(z);
                check(it->second<11520,"paired corner overflow");
                row[m]=it->second;
            }
            next.push_back(row);
        }
        check(poses.size()==11520,"paired corners");
#ifdef WAVE_MARKERS
        source=reps(q.root);mid=q.mid;
        for(U i=0;i<first.size();i++){
            U k=0;
            for(int j=0;j<4;j++)k=next[k][(i>>(4*j))&15];
            first[i]=k;
        }
#endif
    }
    bool possible(U a,U b)const{
#ifdef WAVE_MARKERS
        U k=first[a&65535];
        for(int i=4;i<7;i++)k=next[k][(a>>(4*i))&15];
        for(int i=0;i<7;i++)k=next[k][(b>>(4*i))&15];
        U mask=pairs[k];
        if(!mask)return false;
        // Carry two distinguished sites through 4 triples and 2 turns.
        auto marker=[&](B j){
            j=triple[a&4095][j];
            j=triple[(a>>12)&4095][j];
            j=turn[((a>>24)&15)^8][j];
            j=triple[b&4095][j];
            j=triple[(b>>12)&4095][j];
            j=turn[((b>>24)&15)^8][j];
            return mid[j];
        };
        return (mask&bit(marker(source[0]),marker(source[1])))!=0;
#else
        U k=0;
        for(int i=0;i<7;i++){k=next[k][a&15];a>>=4;}
        for(int i=0;i<7;i++){k=next[k][b&15];b>>=4;}
        return good[k];
#endif
    }
};
using Coverage=array<set<Key>,4>;
static void search(const Input& q,const string& mode,const string& path,Side& a,Coverage* combined){
    auto t=Clock::now();
    auto tails=match(q.mid,solved,"",true);
    int width=mode=="--four"?4:mode=="--three"?3:2;
    bool lanes=width>2||mode=="--lanes";
    unique_ptr<Targets> panel;
    unique_ptr<Finder> finder;
    unique_ptr<CornerGate> gate;
    if(lanes){
        finder=make_unique<Finder>(q,tails,width);
        gate=make_unique<CornerGate>(q,tails,width);
    }else panel=make_unique<Targets>(mode.c_str(),tails);
    ofstream out(path);
    double index=ms(t);
    Side b;
    if(!a.count)a.collect<false,false>(rankOf(q.root),-1,0,0,7);
    b.collect<true,false>(rankOf(q.mid),-1,0,0,7);
    check(a.count==75091968&&b.count==a.count,"seven mass");
    double lists=ms(t)-index;
    vector<U> head(WIDTH),link;
    array<L,256> count{};
    L total=0,retained=0;
    for(U k=0;k<a.bins.size();k++){
        auto& l=a.bins[k];auto& r=b.bins[k];
        link.resize(r.size());
        for(U j=0;j<r.size();j++){
            auto& h=head[r[j].key];link[j]=h;h=j+1;
        }
        for(auto [u,key]:l)for(U i=head[key];i;i=link[i-1]){
            U v=r[i-1].path;
            if(!allowTurn[(u>>24)&15][v&15])continue;
            count[u&255]++;total++;
            if(lanes&&!gate->possible(u,v))continue;
#ifdef WAVE_MARKERS
            if(!lanes&&!panel->possible(u,v))continue;
#endif
            retained++;
            auto p=word(u,7)+word(v,7);
            if(lanes)finder->run(p,out);
            else panel->scan(pullback(p),p,out);
        }
        for(auto& z:r)head[z.key]=0;
        if(!combined)vector<Record>().swap(l);
        vector<Record>().swap(r);
    }
    out.close();check(bool(out),"write");
    if(!combined)for(int i=0;i<256;i++)if(count[i])cout<<"opening "<<word(i,2)<<" count "<<count[i]<<'\n';
    if(lanes){
        auto& s=finder->states;L both=0,three=0,four=0;
        for(auto& key:s[0])if(s[1].count(key)){
            both++;if(s[2].count(key)){three++;four+=s[3].count(key);}
        }
        cout<<"total "<<total<<" retained "<<retained<<" paths "<<finder->hits
            <<" first "<<s[0].size()<<" second "<<s[1].size()<<" both "<<both
            <<" third "<<s[2].size()<<" three "<<three<<" fourth "<<s[3].size()<<" four "<<four
            <<" tails "<<tails.size()<<" index_ms "<<index<<" lists_ms "<<lists<<" elapsed_ms "<<ms(t)<<endl;
        if(combined)for(int j=0;j<4;j++)(*combined)[j].merge(s[j]);
        return;
    }
    Hist h;
    for(auto& rows:panel->lanes){
        check(rows.count(wanted(0))&&rows.count(wanted(1)),"missing corner");
        h[rows.size()]++;
    }
    cout<<"total "<<total<<" retained "<<retained<<" targets "<<panel->bodies.size()<<" candidates "<<panel->checked
        <<" paths "<<panel->matches<<" index_ms "<<index<<" lists_ms "<<lists
        <<" elapsed_ms "<<ms(t)<<" hist";
    for(auto [z,n]:h)cout<<" "<<z<<":"<<n;
    cout<<endl;
}
int main(int argc,char** argv)try{
    check(argc==5,"queries row targets output");setup();labels();tables();
    for(int i=0;i<4096;i++)triple[i]=back(id,word(i,3));
    auto qs=names::inputs(argv[1]);
    Side a;
    if(string(argv[2])=="--shared"){
        check(string(argv[3])=="--four","shared mode requires four corners");
        auto t=Clock::now();Coverage s;
        for(U i=0;i<qs.size();i++){
            check(qs[i].root==qs[0].root,"different root");
            search(qs[i],argv[3],string(argv[4])+to_string(i),a,&s);
        }
        L both=0,three=0,four=0;
        for(auto& key:s[0])if(s[1].count(key)){
            both++;if(s[2].count(key)){three++;four+=s[3].count(key);}
        }
        cout<<"shared "<<qs.size()<<" first "<<s[0].size()<<" second "<<s[1].size()
            <<" both "<<both<<" third "<<s[2].size()<<" three "<<three
            <<" fourth "<<s[3].size()<<" four "<<four<<" elapsed_ms "<<ms(t)<<endl;
    }else search(qs.at(stoul(argv[2])),argv[3],argv[4],a,nullptr);
    return 0;
}catch(exception& e){cerr<<e.what()<<endl;return 1;}
