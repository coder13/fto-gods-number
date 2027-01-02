// Exact breadth-first distances to the solved unnamed-centre template.
// Every key is a pair of ranks in [0,15400), in one canonical edge bucket.
#define PACKED_LIBRARY
#include "twist_packed.cpp"
#include <map>
using Pattern=array<B,12>;
constexpr int P=15400;
vector<Pattern> pat;
vector<S> rankOf(1<<24,65535);
int where[60],slots[2][12];
int rankPattern(Pattern a){
    int names[4]={-1,-1,-1,-1},n=0,v=0;
    for(int k:a){
        if(names[k]<0)names[k]=n++;
        v=4*v+names[k];
    }
    return rankOf[v];
}
void patterns(Pattern a,int j,int n,array<int,4> counts){
    if(j==12){
        int v=0;for(auto k:a)v=4*v+k;
        rankOf[v]=pat.size();pat.push_back(a);return;
    }
    for(int k=0;k<min(n+1,4);k++)if(counts[k]<3){
        a[j]=k;counts[k]++;patterns(a,j+1,max(n,k+1),counts);counts[k]--;
    }
}
struct Shuffle{
    int flip;
    array<vector<S>,2> lut;
    U apply(U x)const{
        int a=x/P,b=x%P;
        return P*lut[0][flip?b:a]+lut[1][flip?a:b];
    }
};
Shuffle* sh[17][G];
map<State,Shuffle> dictionaries;
void prepare(){
    patterns({},0,0,{});
    check(pat.size()==P,"partition count");
    int i[2]={};
    for(int j=36;j<60;j++){
        int s=part(j);
        where[j]=i[s];slots[s][i[s]++]=j;
    }
    for(int m=0;m<=16;m++)for(U g=0;g<G;g++){
        State src{};
        for(int j=36;j<60;j++)src[j]=moves[m][pos[g][j]];
        auto [it,added]=dictionaries.try_emplace(src);
        auto& t=it->second;
        sh[m][g]=&t;
        if(!added)continue;
        t.flip=part(src[36]);
        for(int s=0;s<2;s++){
            array<int,12> loc;
            for(int j=0;j<12;j++){
                int a=src[slots[s][j]];
                check(part(a)==(s^t.flip),"mixed palettes");
                loc[j]=where[a];
            }
            vector<B> seen(P);
            for(auto& x:pat){
                Pattern y;
                for(int j=0;j<12;j++)y[j]=x[loc[j]];
                int r=rankPattern(y);
                check(r<P && !seen[r]++,"nonbijective");
                t.lut[s].push_back(r);
            }
        }
    }
}
U normKey(U e,U v){
    U best=v;
    for(int g:ties[e])best=min(best,sh[16][g]->apply(v));
    return best;
}
pair<U,U> query(const State& x){
    Edge a;copy_n(x.begin()+24,12,a.begin());
    auto [q,g]=canonical(a);
    U e=edgeId.at(edgeCode(q)),v=0;
    for(int s=0;s<2;s++){
        Pattern y;
        for(int j=0;j<12;j++){
            int k=x[slots[s][j]];
            check(k>=36&&k<44&&alph[s][digit[k-36]]==k,"colour");
            y[j]=digit[k-36];
        }
        int r=rankPattern(y);check(r<P,"pattern");v=v*P+r;
    }
    return {e,normKey(e,sh[16][g]->apply(v))};
}
// For an edge+partition stabilizer, the colour assignments are two
// permutations. If the palettes exchange, the second is forced by the
// first and the squared action must fix the first.
int fixedNames(int g,U v){
    int flip=sh[16][g]->flip,ways=1;
    for(int s=0;s<2-flip;s++){
        auto& a=pat[s?v%P:v/P];
        array<int,4> pull{-1,-1,-1,-1},c{},name{0,1,2,3};
        for(int i=0;i<12;i++){
            int j=pos[g][slots[s][i]];
            if(flip)j=pos[g][j];
            int k=a[where[j]];
            check(pull[a[i]]<0 || pull[a[i]]==k,"block action");
            pull[a[i]]=k;
        }
        for(int i=0;i<4;i++){
            int y=col[g][alph[s][i]];
            if(flip)y=col[g][y];
            c[i]=digit[y-36];
        }
        int n=0;
        do{
            bool ok=true;
            for(int i=0;i<4;i++)ok&=name[i]==c[name[pull[i]]];
            n+=ok;
        }while(next_permutation(name.begin(),name.end()));
        ways*=n;
    }
    return ways;
}
struct Totals{
    L keys=0,bodies=0,positions=0;
    void add(U e,U v){
        int h=1,b=576;
        for(int g:ties[e])if(sh[16][g]->apply(v)==v){h++;b+=fixedNames(g,v);}
        check(b%h==0 && 48%h==0,"orbit size");
        keys++;bodies+=b/h;positions+=L(48/h)*576*C;
    }
};
using Shell=vector<vector<U>>;
#ifndef GLOBAL_TEMPLATE_LIBRARY
int main(int argc,char** argv)try{
    check(argc==2,"maximum depth");int depth=stoi(argv[1]);
    check(depth>=1&&depth<=10,"depth");
    threads=1;
    ifstream f("model",ios::binary);
    read(f,solved);read(f,D);read(f,moves);read(f,corners);
    for(U g=0;g<G;g++){read(f,pos[g]);read(f,col[g]);}
    for(U i=0;i<N;i++){read(f,edges[i]);read(f,orderH[i]);}
    read(f,control);check(f.peek()==EOF,"model tail");
    prepare();buildGraph();
    cerr<<"setup "<<seconds()<<endl;
    Shell prev(N),front(N);
    auto [root,key]=query(solved);
    front[root].push_back(key);
    Totals cumulative;cumulative.add(root,key);
    cout<<0<<" 1 1 "<<cumulative.bodies<<" "<<cumulative.positions<<endl;
    ofstream file("templates",ios::binary);
    for(int d=1;d<=depth;d++){
        Shell next(N);
        Totals layer;
        Keys table;
        L probes=0;
        for(U e=0;e<N;e++){
            size_t n=0;
            for(auto a:incoming[e])n+=front[a.from].size();
            if(n){
                table.clear(n+prev[e].size()+front[e].size());
                for(auto i:prev[e])table.insert(i);
                for(auto i:front[e])table.insert(i);
                probes+=n;
                for(auto a:incoming[e]){
                    auto& t=*sh[a.m][a.g];
                    for(auto x:front[a.from]){
                        U v=t.apply(x);
                        if(orderH[e]!=1)v=normKey(e,v);
                        if(table.insert(v)){
                            layer.add(e,v);
                            if(d<=9)next[e].push_back(v);
                        }
                    }
                }
            }
            if(d<=9){
                auto& x=next[e];sort(x.begin(),x.end());
                U n=x.size();
                file.write((char*)&n,sizeof(n));if(n)file.write((char*)x.data(),4*n);
            }
        }
        check(probes==16ULL*accumulate(front.begin(),front.end(),L(0),
            [](L n,const auto& a){return n+a.size();}),"extension count");
        cumulative.keys+=layer.keys;cumulative.bodies+=layer.bodies;cumulative.positions+=layer.positions;
        cout<<d<<" "<<layer.keys<<" "<<cumulative.keys<<" "<<cumulative.bodies<<" "<<cumulative.positions<<endl;
        cerr<<d<<" "<<seconds()<<endl;
        prev=move(front);front=move(next);
    }
    file.close();check(bool(file),"index output");
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
#endif
