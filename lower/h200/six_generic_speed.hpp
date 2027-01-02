// Driver is compiled by six_generic_speed.py against the frozen worker.
// All state is temporary. Compare raw paths as well as accepted states.
using Signature=array<U,3>;
vector<Inc> invertJob(U f){
    vector<S> actions;
    for(auto& choice:bySite)for(S g:choice)
        if(col[g][24]==edges[f][ip[g][24]-24])actions.push_back(g);
    check(actions.size()==48,"normalization cardinality");
    vector<Inc> records;
    for(B v=0;v<48;v++){
        B back[36]{};
        for(B k=24;k<36;k++)back[body[0][v][k]]=k;
        check(back[24]==24,"normalization");
        for(S g:actions){
            Edge raw;
            for(U k=0;k<12;k++)raw[k]=back[ic[g][edges[f][ip[g][k+24]-24]]];
            auto i=edgeId.find(edgeCode(raw));
            if(i==edgeId.end())continue;
            if(orderH[f]>1&&any_of(records.begin(),records.end(),
                [&](auto& x){return x.e==i->second&&x.v==v;}))continue;
            records.push_back({i->second,g,v});
        }
    }
    sort(records.begin(),records.end(),[](auto a,auto b){return tie(a.e,a.v,a.g)<tie(b.e,b.v,b.g);});
    L mass=0;for(auto j:records)mass+=48/orderH[j.e];
    check(mass*orderH[f]==48*48,"inverse mass");
    return records;
}
// S4 acts by all invertible affine maps on the pair of two-bit planes.
// Set an origin independently for each palette and sort the three
// nonzero linear forms. Extremal forms suffice because the third is XOR.
inline L affineKey(L raw){
    L x=raw&odd,y=(raw>>1)&odd;
    L a=odd^blue,b=blue;
    x^=(L(0)-((x>>12)&1))&a;
    y^=(L(0)-((y>>12)&1))&a;
    x^=(L(0)-(x&1))&b;
    y^=(L(0)-(y&1))&b;
    auto pair=[&](L m){
        L p=x&m,q=y&m,r=p^q;
        return min(min(p,q),r)|(max(max(p,q),r)<<1);
    };
    return pair(a)|pair(b);
}
template<bool filter>struct Compact{
    vector<LongPath> paths;
    vector<U> offset;
    vector<L> table,bits;
    size_t mask=0;
    L candidates=0,admitted=0;
    static constexpr L empty=~L(0);
    static L hashKey(L key){return (key*0x9e3779b97f4a7c15ULL);}
    size_t index(L h)const{return (h>>32)&mask;}
    static L bitsFor(L h){return (L(1)<<(h&63))|(L(1)<<((h>>6)&63))|(L(1)<<((h>>12)&63));}
    static U block(L h){return (h>>18)&((1<<19)-1);}
    void fillIndex(const Front& shell,U f){
        size_t n=8;while(n<2*probeN[f])n*=2;
        table.assign(n,empty);mask=n-1;
        if(filter)bits.assign(1<<19,0);
        L total=0;
        for(auto a:incoming[f])for(auto b:incoming[a.from])
        for(auto c:incoming[b.from])for(auto d:incoming[c.from]){
            LongPath path={d,c,b,a};
            if(!ordered(path))continue;
            auto& rows=shell[d.from];if(rows.empty())continue;
            State p=moves[16],cm=moves[16];
            for(auto l:path){
                p=mul(p,mul(moves[l.m],pos[l.g]));
                for(int j=36;j<44;j++)cm[j]=col[l.g][cm[j]];
            }
            twist_fast::Mapping map;map.build(moves[16],p,cm);
            twist_fast::Shuffle plan;plan.build(map);
            U j=0;
            for(U i=0;i<rows.size();i++){
                if((i&16383)==0){
                    j=paths.size();check(j<262143,"too many paths");
                    paths.push_back(path);offset.push_back(i);
                }
                L h=hashKey(affineKey(plan(rows[i].row)));
                if(filter)bits[block(h)]|=bitsFor(h);
                auto pos=index(h);
                while(table[pos]!=empty)pos=(pos+1)&mask;
                table[pos]=(L(j)<<46)|(L(i&16383)<<32)|U(h);total++;
            }
        }
        check(total==probeN[f],"short index");
        cout<<" right_MiB "<<double((table.size()+bits.size())*8)/(1<<20);
    }
    void searchAll(const Front& shell,U f,Results *res){
        for(auto j:dest[f])iterate(shell,j.e,[&](const Path& path,const vector<Lift>& rows){
            if(!ordered(path))return;
            Plan plan[2];
            for(U t=0;t<2;t++){
                plan[t].build(path,body[t][j.v],j.g);
                res[t].scanned+=rows.size();
            }
            for(auto& x:rows)for(U t=0;t<2;t++){
                L raw=plan[t].fast(x.site),h=hashKey(affineKey(raw));
                if(filter&&(bits[block(h)]&bitsFor(h))!=bitsFor(h))continue;
                ++admitted;
                for(auto i=index(h);table[i]!=empty;i=(i+1)&mask){
                    L slot=table[i];
                    if(U(slot)!=U(h))continue;
                    ++candidates;
                    auto& p=paths[slot>>46];
                    auto& y=shell[p[0].from][offset[slot>>46]+((slot>>32)&16383)];
                    L z=y.row;
                    for(auto a:p)z=centre[a.m][a.g](z);
                    if(quotient(z)!=quotient(raw))continue;
                    res[t].matchesSeen++;
                    res[t].record(t,j,pathword(x,8,path),pathword(y,8,p),raw==(z&MASK));
                }
            }
        });
    }
};
void compare(const Results *a,const Results *b){
    for(int t=0;t<2;t++){
        check(a[t].matchesSeen==b[t].matchesSeen&&a[t].scanned==b[t].scanned
            &&a[t].hits.size()==b[t].hits.size(),"different totals");
        for(auto& [s,h]:a[t].hits){
            auto& k=b[t].hits.at(s);
            check(h.v==k.v&&h.g==k.g&&h.left==k.left&&h.right==k.right,"different raw path");
        }
    }
}
template<bool filter>void trial(const Front& shell,U f,const Results *ref){
    Results s[2];
    double t=seconds();Compact<filter> q;
    q.fillIndex(shell,f);double split=seconds();
    q.searchAll(shell,f,s);
    cout<<" filter "<<filter<<" build "<<split-t<<" scan "<<seconds()-split
        <<" total "<<seconds()-t<<" admitted "<<q.admitted<<" candidates "<<q.candidates<<endl;
    compare(s,ref);
}
void baseline(const Front& shell,U f,Results *s){
    double t=seconds();Right r;r.buildIndex(shell,f);double split=seconds();
    search(shell,f,r,s,2);
    cout<<" right_MiB "<<double(r.table.size()*sizeof(Entry))/(1<<20)<<" baseline build "<<split-t<<" total "<<seconds()-t<<endl;
}
int main(){
    threads=1;
    ifstream f("model",ios::binary);
    read(f,solved);read(f,D);read(f,moves);read(f,corners);
    for(int g=0;g<G;g++){read(f,pos[g]);read(f,col[g]);}
    for(U i=0;i<N;i++){read(f,edges[i]);read(f,orderH[i]);}
    read(f,control);read(f,rot);read(f,A);read(f,base);read(f,orient);
    buildMoves();buildGraph();setup();
    for(U i=0;i<2;i++)for(U v=0;v<48;v++){
        S g=orient[v];body[i][v]=mul(col[g],mul(base[i],pos[g]));
    }
    double t=seconds();graph();cout<<"full graph "<<seconds()-t<<endl;
    t=seconds();
    U k=0;
    for(U j=0;j<N;j++){
        // Check a 1% ordinary sample and every atypical degree valence.
        if(j%100!=66&&dest[j].size()==48)continue;
        auto rows=invertJob(j);
        check(rows.size()==dest[j].size(),"lost incidence");
        for(U a=0;a<rows.size();a++){
            auto x=rows[a],y=dest[j][a];
            check(x.e==y.e&&x.v==y.v&&x.g==y.g,"wrong incidence");
        }
        k++;
    }
    cout<<"inverse "<<k<<" seconds "<<seconds()-t<<endl;
    U job=66;
    Front shell(N);
    labeled::expand(8,[&](U j,const vector<Lift>& v){shell[j]=v;});
    census(shell);
    Results ref[2],again[2];
    baseline(shell,job,ref);
    trial<false>(shell,job,ref);
    trial<true>(shell,job,ref);
    trial<true>(shell,job,ref);
    trial<false>(shell,job,ref);
    baseline(shell,job,again);
    compare(ref,again);
    for(int i=0;i<2;i++)ref[i].save(i);
    cout<<"all comparisons passed"<<endl;
}
