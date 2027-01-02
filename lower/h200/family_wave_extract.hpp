// Reconstruct only requested completed families. Fall back to an actual
// suffix in the corpus once there is no strictly cheaper graph neighbour.
struct Need {U i; B cost; string path;};
static vector<map<U,Need>> wanted;
static vector<int> selected;
static vector<bool> used;
static bool leaf(int t,U i,B& m,U& j){
    auto& n=nodes[t];
    for(m=0;m<16;m++){
        auto [u,g]=n.edge[m];if(u<0)continue;
        j=act[g][turns[m][i]];
        if(nodes[u].cost[j]<n.cost[i])return false;
    }
    return true;
}
static void request(int t,U i){
    B m;U j;
    used[t]=true;
    while(!leaf(t,i,m,j)){t=nodes[t].edge[m].to;i=j;used[t]=true;}
    wanted[t].try_emplace(i,Need{i,nodes[t].cost[i],{}});
}
static void supply(Arc p,U i,const B* w,B n,int deferred=-1){
    auto& needs=wanted[p.to];
    if(needs.empty())return;
    U k=act[p.g][i];
    B len=n+(deferred>=0);
    if(nodes[p.to].cost[k]!=len)return;
    for(U h:nodes[p.to].stab){
        auto it=needs.find(act[h][k]);
        if(it==needs.end()||!it->second.path.empty())continue;
        auto& answer=it->second;
        check(answer.cost==len,"seed distance");
        U g=mult[p.g][h];
        // First byte is a presence marker, including the empty solution.
        answer.path.push_back('!');
        if(deferred>=0)answer.path+=char(turn[g][deferred]);
        for(B r=0;r<n;r++)answer.path+=char(turn[g][w[r]]);
    }
}
static void recover(unsigned strip){
    ifstream f("complete.txt");
    string tag,raw,s;
    for(size_t k=0;k<roots.size();k++){
        check(bool(f>>tag>>raw)&&tag=="FTO1"&&readhex<36>(raw)==input[k],"header");
        for(U i=0;i<N;i++){
            check(bool(f>>s),"short source");
            B w[23],len;decode(s,w,len);
            Arc a=roots[k];U pos=i;
            supply(a,pos,w,len);
            for(B j=0;j<len&&j<strip;j++){
                B m=w[j];
                if(j+1<len&&m%8!=w[j+1]%8&&commutes[m][w[j+1]]){
                    Arc q=a;
                    if(advance(q,w[j+1]))
                        supply(q,turns[w[j+1]][pos],w+j+2,len-j-2,m);
                }
                if(!advance(a,m))break;
                pos=turns[m][pos];
                supply(a,pos,w+j+1,len-j-1);
            }
        }
    }
}
static string answer(int t,U i){
    B m;U j;
    if(leaf(t,i,m,j)){
        auto& s=wanted[t].at(i).path;
        check(!s.empty(),"missing seed");return s.substr(1);
    }
    auto [u,g]=nodes[t].edge[m];
    auto tail=answer(u,j);
    string s(1,char(m));
    for(B a:tail)s+=char(back[g][a]);
    return s;
}
static void writeLedgers(){
    ofstream f("new.txt");check(bool(f),"new.txt");
    for(int t:selected){
        f<<"FTO1 "<<hex(nodes[t].key)<<"\n";
        for(U i=0;i<N;i++){
            auto w=answer(t,i);
            check(w.size()==nodes[t].cost[i]&&w.size()<=23,"solution length");
            Row x,y;
            copy_n(corners[i].begin(),24,x.begin());
            copy_n(nodes[t].key.begin(),36,x.begin()+24);
            for(B a:w){
                for(int k=0;k<60;k++)y[k]=x[moves[a][k]];
                x=y;
                f<<"0123456789abcdef"[a];
            }
            check(find(begin(frames),end(frames),x)!=end(frames),"recovery replay");
            if(w.empty())f<<'-';
            f<<'\n';
        }
    }
    f.close();check(bool(f),"ledger write");
}
static void exportNew(const char* existing,unsigned strip){
    ifstream in(existing);check(bool(in),"baseline");
    map<Body,int> prior;string line,raw;
    while(getline(in,line)){
        istringstream row(line);check(bool(row>>raw),"baseline key");
        check(prior.emplace(readhex<36>(raw),1).second,"duplicate baseline");
    }
    wanted.resize(nodes.size());used.resize(nodes.size());
    for(auto& [key,t]:ids)if(!prior.count(key)&&
               *max_element(nodes[t].cost.begin(),nodes[t].cost.end())<miss){
        selected.push_back(t);
        for(U i=0;i<N;i++)request(t,i);
    }
    L leaves=0;
    for(auto& v:wanted)leaves+=v.size();
    if(!selected.empty())recover(strip);
    writeLedgers();
    ofstream a("subgraph.tsv"),b("leaves.tsv");
    for(auto& [key,t]:ids)if(used[t]){
        a<<hex(key)<<'\t'<<(find(selected.begin(),selected.end(),t)!=selected.end())<<'\n';
        for(auto& [i,u]:wanted[t]){
            b<<hex(key)<<'\t'<<i<<'\t';
            if(u.path.size()==1)b<<'-';
            for(B v:u.path.substr(1))b<<"0123456789abcdef"[v];
            b<<'\n';
        }
    }
    a.close();b.close();check(bool(a)&&bool(b),"proof files");
    cerr<<"export "<<selected.size()<<" leaves "<<leaves<<" seconds "<<elapsed()<<endl;
}
static void compact(const char* graphPath,const char* seedsPath){
    graph(0,0,graphPath);
    ifstream a(graphPath),b(seedsPath);
    check(bool(a)&&bool(b),"compact inputs");
    wanted.resize(nodes.size());
    string k,s;
    unsigned number=0,i;
    while(a>>k){
        unsigned flag=0;check(bool(a>>flag)&&flag<=1,"target marker");
        check(number<nodes.size()&&nodes[number].key==readhex<36>(k),"noncanonical body");
        if(flag)selected.push_back(int(number));
        number++;
    }
    check(a.eof()&&number==nodes.size()&&!selected.empty(),"missing target");
    while(b>>k){
        check(bool(b>>i>>s)&&i<N,"leaf input");
        int t=ids.at(readhex<36>(k));
        B w[23],len;decode(s,w,len);
        Body key=nodes[t].key;U j=i;
        string text="!";
        for(B l=0;l<len;l++){
            key=moved(key,w[l]);j=turns[w[l]][j];text+=char(w[l]);
        }
        bool solvedHere=false;
        for(auto& f:frames)if(equal(key.begin(),key.end(),f.begin()+24)&&
                equal(corners[j].begin(),corners[j].end(),f.begin()))solvedHere=true;
        check(solvedHere,"invalid leaf");
        check(wanted[t].emplace(U(i),Need{U(i),len,text}).second,"duplicate leaf");
        nodes[t].cost[i]=len;
    }
    check(b.eof(),"failed reading leaves");
    packed(false);
    for(int t:selected)check(*max_element(nodes[t].cost.begin(),nodes[t].cost.end())<miss,
                               "incomplete family");
    writeLedgers();
}
