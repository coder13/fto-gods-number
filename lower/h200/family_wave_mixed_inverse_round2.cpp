// Reuse verified inverse transfers as partial source ledgers in both sides.
#define FAMILY_CROSS_LIBRARY
#include "family_wave_cross.cpp"
using namespace atlas;
int main(int argc,char**argv)try{
    ios::sync_with_stdio(false);cin.tie(nullptr);
    ck(argc==8,"bodies complete all_keys inverse_index witnesses output proofs");
    init();ifstream in(argv[1]);string s;
    while(in>>s)roots.push_back({parseBody(s),{}});
    ck(in.eof()&&roots.size(),"bodies");partition();ledgers.load(argv[2]);
    cross::build();cross::Join join;
    cross::pairBlocks([&](int j,int a,int k,int b,int g,P y){join.add(j,a,k,b,g,y);});
    vector<P> keys;vector<cross::Found> targets;
    ifstream kf(argv[3]);while(kf>>s){
        P key=parseBody(s);auto it=join.all.find(key);ck(it!=join.all.end(),"key");
        keys.push_back(key);targets.push_back(it->second);
    }
    ck(kf.eof(),"keys");
    map<P,int> keyIndex;
    for(int k=0;k<int(keys.size());k++)keyIndex.emplace(keys[k],k);
    map<int,vector<pair<int,string>>> partial;
    ifstream wf(argv[5]);string key,raw,w;int i;
    while(wf>>key>>raw>>i>>w){
        int k=keyIndex.at(parseBody(key));ck(i>=0&&i<K&&targets[k].raw==parseBody(raw),"input row");
        partial[k].push_back({i,w});
    }
    ck(wf.eof()&&!partial.empty(),"witness tail");
    map<P,int> cellIndex;
    for(int c=0;c<int(cells.size());c++)cellIndex.emplace(cells[c].base,c);
    vector<int> old;for(auto& c:cells)old.push_back(c.refs.size());
    set<int> wanted;
    ifstream chosen(argv[4]);while(chosen>>key)wanted.insert(keyIndex.at(parseBody(key)));
    ck(chosen.eof()&&!wanted.empty(),"chosen");
    vector<pair<int,int>> order;
    for(auto& [k,v]:partial)order.emplace_back(-int(v.size()),k);
    sort(order.begin(),order.end());
    for(int j=0;j<min(64,int(order.size()));j++)wanted.insert(order[j].second);
    L rowsAdded=0;int refs=0;
    for(auto& [k,lines]:partial){
        P raw=targets[k].raw,low[2];low[0].fill(255);low[1].fill(255);
        struct Ref{int g,j;const Class* cls;};vector<Ref> best[2];
        for(int g=0;g<G;g++){
            int j,sideIndex=side[g];const Class* cls;
            P b=normalize(image(raw,g),j,cls);
            if(b<low[sideIndex]){low[sideIndex]=b;best[sideIndex].clear();best[sideIndex].push_back({g,j,cls});}
            else if(b==low[sideIndex])best[sideIndex].push_back({g,j,cls});
        }
        int r=roots.size();roots.push_back({raw,{}});
        vector<MoveList> words(K);for(auto& a:words)a.len=255;
        for(auto& [index,path]:lines){
            auto& a=words[index];ck(a.len==255,"duplicate partial");
            a.len=path=="-"?0:path.size();ck(a.len<=23,"path length");
            P x=raw;copy_n(rows[index].begin(),24,x.begin());
            for(int j=0;j<a.len;j++){
                char c=path[j];int m=c<='9'?c-'0':10+c-'a';ck(m>=0&&m<16,"turn");
                a.move[j]=m;x=prod(x,mv[m]);
            }
            bool ok=false;for(auto& rotp:rot)ok|=x==prod(sol,rotp);
            ck(ok,"partial replay");rowsAdded++;
        }
        ledgers.data.insert(ledgers.data.end(),words.begin(),words.end());
        for(int sideIndex:{0,1}){
            auto it=cellIndex.find(low[sideIndex]);if(it==cellIndex.end())continue;
            auto& cell=cells[it->second];
            for(auto a:best[sideIndex])for(int h0:a.cls->lifts){
                int h=h0*81+a.j;
                ck(body(at(cell.base,h))==image(raw,a.g),"partial alignment");
                cell.refs.push_back({r,a.g,h});refs++;
            }
        }
    }
    vector<int> affected,other;
    for(int k=0;k<int(targets.size());k++){
        auto m=targets[k].m;
        bool hit=int(cells[m.first].refs.size())>old[m.first]||int(cells[m.second].refs.size())>old[m.second];
        if(wanted.count(k))affected.push_back(k);
        else if(hit)other.push_back(k);
    }
    auto hash=[&](int k){L h=0xcbf29ce484222325ULL;for(int j=24;j<60;j++){h^=keys[k][j];h*=0x100000001b3ULL;}return h^(h>>29);};
    sort(other.begin(),other.end(),[&](int a,int b){return make_pair(hash(a),a)<make_pair(hash(b),b);});
    for(int j=0;j<min(64,int(other.size()));j++)affected.push_back(other[j]);
    ofstream selection(string(argv[6])+".selected");
    for(int k:affected)selection<<text(keys[k])<<"\n";
    selection.close();ck(bool(selection),"selection");
    cout<<"partial_rows "<<rowsAdded<<" refs "<<refs<<" affected "<<affected.size()<<endl;
    auto t=Clock::now();
    auto solve=[](const cross::Side& side,int i,int begin,int end,string& out){
        C c;for(int j=0;j<24;j++)c[j]=side.col[rows[i][side.pos[j]]];
        int idx=ledgers.rank(c);auto& m=metric[0];
        for(int k=begin;k<end;k++){
            auto& src=side.src[k];auto& w=ledgers.data[src.source*K+src.index(idx)];
            if(w.len==255)continue;
            Ball b=src.get(idx);auto& p=m.path[m.walk(side.base,b.a)];
            if(p.n>b.r)continue;
            auto append=[&](int v){out+="0123456789abcdef"[twist[side.g][v]];};
            for(int j=0;j<p.n;j++){int d=p.steps[j];append(F[0][d%4]+8*(d/4));}
            int j=0;while(j<w.len&&m.alphabet[twist[src.g][w.move[j]]]>=0)j++;
            while(j<w.len)append(twist[src.g][w.move[j++]]);
            ck(out.size()<=23,"path cost");return true;
        }
        return false;
    };
    ofstream out(argv[6]),proof(argv[7]);ck(bool(out)&&bool(proof),"output");
    L gain=0,direct=0;int closed=0,changed=0;
    for(int k:affected){
        auto& hit=targets[k];auto m=hit.m;
        cross::Side a(m.first,m.v,0),b(m.second,m.w,m.g);
        int n=0,e=0;
        for(int i=0;i<K;i++){
            string path;
            bool was=solve(a,i,0,old[m.first],path)||solve(b,i,0,old[m.second],path);
            if(was){n++;continue;}
            bool yes=solve(a,i,old[m.first],a.src.size(),path)||solve(b,i,old[m.second],b.src.size(),path);
            if(!yes)continue;
            P x=hit.raw;copy_n(rows[i].begin(),24,x.begin());
            for(char c:path)x=prod(x,mv[c<='9'?c-'0':10+c-'a']);
            bool ok=false;for(auto& r:rot)ok|=x==prod(sol,r);ck(ok,"expanded replay");
            proof<<text(keys[k])<<" "<<text(hit.raw)<<" "<<i<<" "<<(path.empty()?"-":path)<<"\n";
            e++;
        }
        direct+=n;gain+=e;changed+=e>0;closed+=n+e==K;
        if(e)out<<text(keys[k])<<" "<<text(hit.raw)<<" "<<n<<" "<<e<<"\n";
    }
    ck(bool(out)&&bool(proof),"write");
    cout<<"tested "<<affected.size()<<" direct "<<direct<<" added "<<gain<<" changed "<<changed
        <<" complete "<<closed<<" expansion_ms "<<millis(t)<<endl;
}catch(exception& e){cerr<<e.what()<<endl;return 1;}
