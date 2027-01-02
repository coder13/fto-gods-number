// Bounded experiment. Add one-turn neighbors of selected original ledgers
// as partial sources, without changing the original cross-side target panel.
#define FAMILY_CROSS_LIBRARY
#include "family_wave_cross.cpp"
using namespace atlas;
struct PartialPanel {
    int added=0,refs=0; L valid=0,checked=0;
    void extend(int limit,const set<int>& wanted) {
        map<P,int> index;
        for(int i=0;i<int(cells.size());i++) index.emplace(cells[i].base,i);
        int n=int(roots.size());
        vector<int> chosen(n); iota(chosen.begin(),chosen.end(),0);
        auto hash=[&](int i){L h=0xcbf29ce484222325ULL;for(int j=24;j<60;j++){h^=roots[i].b[j];h*=0x100000001b3ULL;}return h^(h>>29);};
        sort(chosen.begin(),chosen.end(),[&](int a,int b){return make_pair(hash(a),a)<make_pair(hash(b),b);});
        roots.reserve(n+2048);ledgers.data.reserve(size_t(n+2048)*K);
        for(int z=0;z<min(limit,n);z++)for(int m=0;m<16;m++){
            int original=chosen[z];P raw=body(prod(roots[original].b,mv[m]));
            P low[2];low[0].fill(255);low[1].fill(255);
            struct Ref{int g,j;const Class* cls;};
            vector<Ref> best[2];
            for(int g=0;g<G;g++){
                int j,s=side[g];const Class* cls;
                P b=normalize(image(raw,g),j,cls);
                if(b<low[s]){best[s].clear();low[s]=b;}
                if(b==low[s])best[s].push_back({g,j,cls});
            }
            bool relevant=false;
            for(int s:{0,1})if(index.count(low[s])&&wanted.count(index.at(low[s])))relevant=true;
            if(!relevant)continue;
            int source=roots.size();roots.push_back({raw,{}});
            vector<MoveList> words(K);for(auto& w:words)w.len=255;
            for(int i=0;i<K;i++){
                auto& old=ledgers.data[original*K+i];
                MoveList w{};int j=0;
                if(old.len<23)w.move[w.len++]=m^8;
                else if(old.len==23&&old.move[0]%8==m%8){
                    if(old.move[0]==(m^8))w.move[w.len++]=m;
                    j=1;
                }else continue;
                while(j<old.len)w.move[w.len++]=old.move[j++];
                ck(w.len<=23,"neighbor length");
                P x=roots[original].b;copy_n(rows[i].begin(),24,x.begin());
                x=prod(x,mv[m]);
                C c=corner(x);int k=ledgers.rank(c);
                ck(body(x)==raw&&words[k].len==255,"neighbor bijection");
                words[k]=w;valid++;
                if(i%211==0){
                    for(int t=0;t<w.len;t++)x=prod(x,mv[w.move[t]]);
                    bool ok=false;for(auto& r:rot)ok|=x==prod(sol,r);
                    ck(ok,"neighbor physical replay");checked++;
                }
            }
            ledgers.data.insert(ledgers.data.end(),words.begin(),words.end());
            for(int s:{0,1}){
                auto it=index.find(low[s]);if(it==index.end()||!wanted.count(it->second))continue;
                auto& cell=cells[it->second];
                for(auto a:best[s])for(int i:a.cls->lifts){
                    int h=i*81+a.j;
                    ck(body(at(cell.base,h))==image(raw,a.g),"neighbor alignment");
                    cell.refs.push_back({source,a.g,h});refs++;
                }
            }
            added++;
        }
    }
};
bool coversRange(const cross::Side& side,int i,int start,int end) {
    C c;for(int j=0;j<24;j++)c[j]=side.col[rows[i][side.pos[j]]];
    int idx=ledgers.rank(c);auto& metricA=metric[0];
    for(int k=start;k<end;k++){
        auto& s=side.src[k];
        if(ledgers.data[s.source*K+s.index(idx)].len==255)continue;
        Ball b=s.get(idx);
        if(metricA.path[metricA.walk(side.base,b.a)].n<=b.r)return true;
    }
    return false;
}
int main(int argc,char**argv)try{
    ios::sync_with_stdio(false);cin.tie(nullptr);
    ck(argc==7||argc==8,"bodies complete prior output count neighbor_sources [keyfile]");
    init();ifstream in(argv[1]);string s;
    while(in>>s)roots.push_back({parseBody(s),{}});
    ck(in.eof()&&roots.size(),"bodies");partition();ledgers.load(argv[2]);
    cross::build();cross::Join join;join.read(argv[3]);
    cross::pairBlocks([&](int j,int a,int k,int b,int g,P y){join.add(j,a,k,b,g,y);});
    vector<pair<L,const pair<const P,cross::Found>*>> sample;
    set<P> selected;
    if(argc==8){
        ifstream keys(argv[7]);string key;
        while(keys>>key)selected.insert(parseBody(key));
        ck(keys.eof()&&!selected.empty(),"keyfile");
    }
    for(auto& item:join.all)if(argc==8?selected.count(item.first):!join.known.count(item.first)){
        L h=0xcbf29ce484222325ULL;for(auto b:item.first){h^=b;h*=0x100000001b3ULL;}
        h^=h>>30;h*=0xbf58476d1ce4e5b9ULL;h^=h>>27;sample.emplace_back(h,&item);
    }
    if(argc==8)ck(sample.size()==selected.size(),"missing key");
    sort(sample.begin(),sample.end(),[](auto a,auto b){return a.first!=b.first?a.first<b.first:a.second->first<b.second->first;});
    set<int> wanted;
    for(int z=0;z<min(stoi(argv[5]),int(sample.size()));z++){
        auto m=sample[z].second->second.m;wanted.insert(m.first);wanted.insert(m.second);
    }
    vector<int> old;for(auto& c:cells)old.push_back(c.refs.size());
    auto t=Clock::now();PartialPanel p;p.extend(stoi(argv[6]),wanted);
    cout<<"partial_sources "<<p.added<<" refs "<<p.refs<<" valid_rows "<<p.valid<<" physical_samples "<<p.checked<<endl;
    ofstream out(argv[4]);ck(bool(out),"output");
    L baseline=0,extended=0,gained=0;int cb=0,ce=0,changed=0;
    auto make=[&](int cell,int v,int g){return cross::Side(cell,v,g);};
    for(int z=0;z<min(stoi(argv[5]),int(sample.size()));z++){
        auto& [key,hit]=*sample[z].second;auto m=hit.m;
        auto a=make(m.first,m.v,0),b=make(m.second,m.w,m.g);
        int base=0,more=0;
        for(int i=0;i<K;i++){
            bool x=coversRange(a,i,0,old[m.first])||coversRange(b,i,0,old[m.second]);
            bool y=x||coversRange(a,i,old[m.first],a.src.size())||coversRange(b,i,old[m.second],b.src.size());
            base+=x;more+=y;
        }
        baseline+=base;extended+=more;gained+=more-base;cb+=base==K;ce+=more==K;changed+=more>base;
        out<<text(key)<<" "<<base<<" "<<more<<"\n";
    }
    ck(bool(out),"write");cout<<"base_rows "<<baseline<<" extended_rows "<<extended<<" gained "<<gained
       <<" base_complete "<<cb<<" extended_complete "<<ce<<" changed "<<changed<<" experiment_ms "<<millis(t)<<endl;
}catch(exception& e){cerr<<e.what()<<endl;return 1;}
