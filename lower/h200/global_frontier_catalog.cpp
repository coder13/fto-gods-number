// Shared radius-eight catalogue and three-turn pullback. Only centres
// are used to group the rows. Keep full states within each bucket.
#define FRONTIER_GATES_LIBRARY
#include "global_frontier_gates.cpp"
struct Catalog : Gates {
    struct Layer {
        vector<U> offset;
        vector<State> entries;
        U count(U i) const {return offset[i+1]-offset[i];}
    };
    Layer eight;
    vector<U> prior, upper;
    State pull[48][16], paint[48][12];
    bool allow[17][17]{};
    void prepareMaps(){
        for(U a=0;a<48;a++){
            U g=spatial[inv[a]];
            for(int m=0;m<16;m++)for(int j=0;j<60;j++)
                pull[a][m][j]=pos[g][moves[m^8][j]];
            for(U edge=0;edge<12;edge++){
                U n=0;
                for(auto h:pure)if(col[h][col[g][24+edge]]==24){
                    for(U j=0;j<44;j++)paint[a][edge][j]=col[h][col[g][j]];
                    n++;
                }
                check(n==1,"pure frame");
            }
        }
        for(int i=0;i<17;i++)for(int j=0;j<17;j++){
            bool commute=true;
            for(int k=0;k<60;k++)commute&=moves[i][moves[j][k]]==moves[j][moves[i][k]];
            allow[i][j]=i==16||j==16||(i%8!=j%8&&(i%8<j%8||!commute));
        }
    }
    void audit(const State& x,U p){
        check(x[24]==24,"normalization");
        for(int i=36;i<60;i++)for(int j=36;j<i;j++)
            check((block(p,i)==block(p,j))==(x[i]==x[j]),"incorrect pattern");
    }
    // At each centre representative collect all neighbors' previous
    // rows, undo the symmetry, undo the turn, and renormalize by colour.
    void catalog(){
        check(solved[24]==24,"home orientation");
        const U n=rep.size();
        Layer b;b.entries.push_back(solved);b.offset.assign(n+1,1);b.offset[0]=0;
        vector<State> buf;
        L previous=1;
        for(int d=1;d<=8;d++){
            Layer next;next.offset.resize(n+1);
            next.entries.reserve(d==8?24000000:b.entries.size()*16);
            L all=0,seen=0;
            for(U i=0;i<n;i++){
                next.offset[i]=next.entries.size();
                if(dist[i]>d)continue;
                buf.assign(b.entries.begin()+b.offset[i],b.entries.begin()+b.offset[i+1]);
                for(int m=0;m<16;m++){
                    U code=owner[sh[m][0]->apply(rep[i])],r=code>>6,a=code%64;
                    if(dist[r]>=d)continue;
                    auto& p=pull[a][m];
                    for(U j=b.offset[r];j<b.offset[r+1];j++){
                        auto& x=b.entries[j];auto& c=paint[a][x[p[24]]-24];
                        State y;
                        for(int k=0;k<60;k++)y[k]=c[x[p[k]]];
                        buf.push_back(y);
                    }
                }
                sort(buf.begin(),buf.end());buf.erase(unique(buf.begin(),buf.end()),buf.end());
                check(!buf.empty(),"unreached bucket");
                if(i%101==0||d<=5)for(auto& x:buf)audit(x,rep[i]);
                if(d==8){
                    // Arrange earlier positions first so a size offset
                    // can select exactly the shortest length-eight rows.
                    auto begin=b.entries.begin()+b.offset[i],end=b.entries.begin()+b.offset[i+1];
                    auto mid=partition(buf.begin(),buf.end(),[&](const State& x){
                        return binary_search(begin,end,x);
                    });
                    check(mid-buf.begin()==end-begin,"prefix partition");
                }
                all+=L(weight[i])*buf.size();seen+=weight[i];
                next.entries.insert(next.entries.end(),buf.begin(),buf.end());
            }
            check(next.entries.size()<nil,"catalogue offset overflow");
            next.offset[n]=next.entries.size();
            if(d==8){
                prior.resize(n);
                for(U i=0;i<n;i++)prior[i]=b.count(i);
            }
            cerr<<"radius "<<d<<" "<<next.entries.size()<<" "<<all-previous<<" "<<all<<" "<<seen<<" "<<seconds()<<endl;
            previous=all;b=move(next);
        }
        eight=move(b);
    }
    // Any shortest prefix ending at the target either has length <8,
    // or passes through shell eight and has a normal remainder <=3.
    // Suffix counts here are upper bounds before duplicate removal.
    void envelopes(){
        const U n=rep.size();
        vector<U> u(n),v(n),w(n),next(n),shell(n);
        for(U i=0;i<n;i++){
            check(eight.count(i)>=prior[i],"shell inclusion");
            u[i]=shell[i]=eight.count(i)-prior[i];
        }
        upper=shell;
        for(int d=1;d<=3;d++){
            int rhs[]={1,2,-3,-4};
            for(U i=0;i<n;i++){
                int64_t x=int64_t(rhs[d])*shell[i]-2LL*u[i]-13LL*v[i]-12LL*w[i];
                for(U j=0;j<16;j++){
                    U t=graph[i][j];x+=int64_t(u[t])+v[t]-v[graph[i][j+16]];
                }
                check(x>=0&&x+upper[i]<nil,"upper range");
                next[i]=x;upper[i]+=next[i];
            }
            w.swap(v);v.swap(u);u.swap(next);
        }
        L mass=0;
        for(U i=0;i<n;i++){upper[i]+=prior[i];mass+=L(upper[i])*weight[i];}
        cerr<<"ceiling "<<mass<<" "<<seconds()<<endl;
    }
    // Backward pull of a fixed sequence of (at most three) final turns.
    // t takes a predecessor at q to the target pattern. The inner loop
    // uses just the canonical representative of q and the inverse frame.
    vector<State> hits;
    void visit(U q,const State& t,B d,B first){
        U code=owner[q],a=code%64,i=code>>6;
        if(eight.count(i)>prior[i]||(!d&&prior[i])){
            State p;auto& h=pos[spatial[inv[a]]];
            for(int k=0;k<60;k++)p[k]=h[t[k]];
            U skip=d?prior[i]:0;
            for(U j=eight.offset[i]+skip;j<eight.offset[i+1];j++){
                auto& x=eight.entries[j];auto& c=paint[a][x[p[24]]-24];
                State y;for(int k=0;k<60;k++)y[k]=c[x[p[k]]];
                hits.push_back(y);
            }
        }
        if(d==3)return;
        for(B m=0;m<16;m++)if(allow[m][first]){
            State s;for(U k=0;k<60;k++)s[k]=moves[m][t[k]];
            visit(sh[m^8][0]->apply(q),s,d+1,m);
        }
    }
    U countAt(U i){
        hits.clear();hits.reserve(upper[i]);
        State id;iota(id.begin(),id.end(),0);
        visit(rep[i],id,0,16);
        check(hits.size()==upper[i],"path count");
        sort(hits.begin(),hits.end());hits.erase(unique(hits.begin(),hits.end()),hits.end());
        for(U j=0;j<hits.size();j+=1024)audit(hits[j],rep[i]);
        return hits.size();
    }
    void controls(){
        ifstream f("distinct.tsv");U p,k,n=0;L visits=0;
        double start=seconds();
        while(f>>p>>k){
            check(p<range,"control key");U i=owner[p]>>6;
            check(rep[i]==p&&countAt(i)==k,"independent bucket count");
            visits+=upper[i];n++;
        }
        check(f.eof()&&n==256,"controls");
        cerr<<"controls "<<n<<" "<<visits<<" "<<seconds()-start<<endl;
    }
    // Save small radius-eight bucket offsets and explicit states for
    // re-use by the re-ranking and independent coverage passes.
    void save(){
        ofstream f("catalog8.tmp",ios::binary);
        auto write=[&](const auto& v){
            f.write((const char*)v.data(),v.size()*sizeof(v[0]));
        };
        write(rep);write(prior);write(eight.offset);write(eight.entries);
        f.close();check(f.good()&&!rename("catalog8.tmp","catalog8"),"catalogue save");
    }
    void load(){
        ifstream f("catalog8",ios::binary);
        auto restore=[&](auto& v,size_t size){
            v.resize(size);f.read((char*)v.data(),size*sizeof(v[0]));
            check(f.good(),"catalogue read");
        };
        vector<U> r;restore(r,rep.size());check(r==rep,"catalogue order");
        restore(prior,r.size());restore(eight.offset,r.size()+1);
        restore(eight.entries,21567756);
        check(eight.offset[0]==0&&eight.offset.back()==eight.entries.size()&&
              is_sorted(eight.offset.begin(),eight.offset.end())&&f.peek()==EOF,"catalogue offsets");
    }
    // Stream the next full layer through one pattern bucket at a time.
    vector<U> ninth(){
        vector<U> n(rep.size());
        L cumulative=0,traffic=0;
        for(U i=0;i<rep.size();i++){
            hits.assign(eight.entries.begin()+eight.offset[i],eight.entries.begin()+eight.offset[i+1]);
            for(int m=0;m<16;m++){
                U code=owner[sh[m][0]->apply(rep[i])],r=code>>6,a=code%64;
                auto& p=pull[a][m];
                for(U j=eight.offset[r]+prior[r];j<eight.offset[r+1];j++){
                    auto& x=eight.entries[j];auto& c=paint[a][x[p[24]]-24];
                    State y;for(int k=0;k<60;k++)y[k]=c[x[p[k]]];
                    hits.push_back(y);
                }
            }
            traffic+=hits.size();
            sort(hits.begin(),hits.end());
            n[i]=unique(hits.begin(),hits.end())-hits.begin();
            check((dist[i]<=9)==(n[i]>0)&&n[i]>=eight.count(i),"radius nine");
            cumulative+=L(n[i])*weight[i];
            if(i%1000000==0)cerr<<"stream "<<i<<" "<<seconds()<<endl;
        }
        cerr<<"radius9 "<<traffic<<" "<<cumulative<<" "<<seconds()<<endl;
        return n;
    }
    void rank(){
        auto nine=ninth();
        vector<U> out(rep.size());
        // One or two turns on the ninth shell, or stop in the ball.
        // F2 = A^2 - A - C - 16 I for the normal two-turn continuations.
        vector<L> firstStep(rep.size());
        for(U i=0;i<rep.size();i++)for(int m=0;m<16;m++){
            U t=graph[i][m];firstStep[i]+=nine[t]-eight.count(t);
        }
        for(U i=0;i<rep.size();i++){
            int64_t n=nine[i]-16LL*(nine[i]-eight.count(i));
            for(int m=0;m<16;m++){
                U t=graph[i][m+16];
                n+=int64_t(firstStep[graph[i][m]])-(nine[t]-eight.count(t));
            }
            check(n>=nine[i]&&n<nil,"radius-nine envelope");out[i]=n;
        }
        layers(true);layers(false);
        ofstream f("catalog-rank.tmp",ios::binary);
        L all=0,corrected=0;
        for(U i=0;i<rep.size();i++){
            U bound=min({U(source[0][i]),upper[i],out[i]});
            check(hard[12][i]<nil&&source[0][i]<nil&&bound>=nine[i],"rank range");
            U row[]={rep[i],weight[i],U(source[0][i]),U(hard[12][i]),upper[i],out[i],nine[i],dist[i]};
            f.write((char*)row,sizeof(row));
            all+=weight[i]*source[0][i];corrected+=L(weight[i])*bound;
        }
        f.close();check(f.good()&&!rename("catalog-rank.tmp","catalog-rank"),"rank save");
        cerr<<"raw and corrected "<<all<<" "<<corrected<<" "<<seconds()<<endl;
    }
    void run(bool ranking){
        build(true);prepareMaps();catalog();envelopes();controls();
        if(ranking){save();rank();}
    }
};
#ifndef FRONTIER_CATALOG_LIBRARY
int main(int argc,char** argv)try{
    check(argc==1||(argc==2&&string(argv[1])=="--rank"),"expected --rank");
    init();Catalog c;c.run(argc==2);
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
#endif
