// Multiple setups reaching the same centre pair. For one specific
// assignment at a time count occupied bins of a single function of
// the output state. Not even the input witnesses have to be unique.
#define FRONTIER_ADAPTIVE_LIBRARY
#include "global_frontier_adaptive.cpp"
#include <unordered_set>
struct Bank : Census {
    vector<L> data[48];
    bool sample=false;
    vector<State> direct;
    static U mix(L z){
        z^=z>>30;z*=0xbf58476d1ce4e5b9ULL;
        z^=z>>27;z*=0x94d049bb133111ebULL;
        return U(z^(z>>31));
    }
    map<Names,U> normalize,denormalize;
    U home;
    Names assignment(const State& x)const{
        Names q;
        for(U b=0;b<8;b++)q[b]=x[slot(home,b)];
        return q;
    }
    void names(){
        groups();home=query(solved).second;input(home);
        for(auto& x:labels)for(U g:pure){
            Names y=x;
            for(auto& z:y)z=col[g][z];
            check(denormalize.emplace(y,g).second,"assignment action");
            for(U h:pure){
                bool inv=true;
                for(U i=0;i<44;i++)inv&=col[h][col[g][i]]==i;
                if(inv)check(normalize.emplace(y,h).second,"inverse class");
            }
        }
        check(normalize.size()==576,"assignment inverses");
        if(!sample)for(U k=0;k<48;k++)data[k].reserve(initial[k][2]+50000);
    }
    void populate(){
        buildMoves();
        ifstream nf("names",ios::binary),f("words",ios::binary);
        State root,turns[16],frames[12];read(nf,root);read(nf,turns);read(nf,frames);
        check(root==solved&&equal(turns,turns+16,moves),"model agreement");
        // These are exactly the frames checked in global_frontier_overlap.
        for(auto& fr:frames){
            bool found=false;
            for(U g:pure){
                bool ok=true;
                for(int j=0;j<60;j++)ok&=fr[j]==col[g][solved[j]];
                found|=ok;
            }
            check(found,"solved frame");
        }
        using Images=array<pair<S,S>,48>;
        map<Names,Images> actions;
        U count=0;
        for(int a;(a=f.get())!=EOF;){
            check(a>=0&&a<12,"bad frame");
            L bits;read(f,bits);U d=bits>>60;bits&=(1ULL<<60)-1;
            count++;
            if(sample&&(count-1)%4096)continue;
            State x=frames[a];
            for(U j=0;j<d;j++){
                State y=x;auto& m=moves[bits&15];bits>>=4;
                for(int i=0;i<60;i++)x[i]=y[m[i]];
            }
            check(!bits,"bad encoding");
            for(int i=36;i<60;i+=3)check(x[i]==x[i+1]&&x[i]==x[i+2],"home triples");
            Corner co;copy_n(x.begin(),24,co.begin());
            U k=cornerId.at(cornerCode(co));check(co==corners[k],"corner id");
            auto [it,fresh]=actions.try_emplace(assignment(x));
            if(fresh){
                U i=0;
                for(U g:spatial){
                    State y;
                    for(int j=0;j<60;j++)y[j]=col[g][x[pos[g][j]]];
                    auto q=assignment(y);U r=lookup.at(q),h=normalize.at(q);
                    U z=0;
                    for(;z<G;z++)if(pos[g]==pos[z]){
                        bool ok=true;
                        for(U j=0;j<44;j++)ok&=col[z][j]==col[h][col[g][j]];
                        if(ok)break;
                    }
                    check(z<G,"symmetry composition");
                    it->second[i++]={r,z};
                }
            }
            for(auto [r,g]:it->second){
                L key=symCorner[g][k];
                for(int j=35;j>=24;j--)key=key*16+(col[g][x[pos[g][j]]]-24);
                data[r].push_back(key);
            }
            if(sample)for(auto g:spatial){
                State y;
                for(int j=0;j<60;j++)y[j]=col[g][x[pos[g][j]]];
                direct.push_back(y);
            }
        }
        check(count==6566532&&f.eof(),"bank length");
        if(!sample)for(U k=0;k<48;k++)check(data[k].size()>=initial[k][2],"short class");
        cerr<<"loaded "<<count<<" "<<seconds()<<endl;
    }
    // Description of a setup from home, encoded as the reverse solution.
    State setup(U n,U code,U target){
        State p; iota(p.begin(),p.end(),0);U x=home;
        for(U j=0;j<n;j++){
            U m=(code&15)^8;code>>=4;
            State t=p;for(U i=0;i<60;i++)p[i]=t[moves[m][i]];
            x=sh[m][0]->apply(x);
        }
        check(!code&&x==target,"setup destination");return p;
    }
    void mark(const State& p,U target,U label,vector<L>& bits,int width){
        Names q{}; // actual source assignment before taking the setup
        for(int j=36;j<60;j++){
            U b=block(home,p[j]),z=labels[label][block(target,j)];
            check(!q[b]||q[b]==z,"incompatible setup");q[b]=z;
        }
        U g=denormalize.at(q),r=lookup.at(q);
        // Precompute a function of the *destination* edge and corner
        // sites. Equal final states must yield the same bit for all routes.
        U lut[4][4096],ch[C];
        int dest[12];
        for(int j=0;j<12;j++)dest[p[24+j]-24]=j;
        for(int i=0;i<4;i++)for(int k=0;k<4096;k++){
            U h=0;
            for(int j=0;j<3;j++){
                U a=(k>>(4*j))&15;
                if(a<12)h^=mix(256*dest[3*i+j]+col[g][24+a]);
            }
            lut[i][k]=h;
        }
        for(int i=0;i<C;i++){
            Corner y;
            for(int j=0;j<24;j++)y[j]=col[g][corners[i][p[j]]];
            ch[i]=mix(4096+cornerId.at(cornerCode(y)));
        }
        for(L row:data[r]){
            U h=lut[0][row&4095]^lut[1][(row>>12)&4095]^lut[2][(row>>24)&4095]^
                lut[3][(row>>36)&4095]^ch[row>>48];
            bits[h>>(38-width)]|=1ULL<<(h&63);
        }
    }
    // Independent direct-site replay for every 4096th input. Move each
    // full state before determining its target class. Do not use the
    // packed edges, source-class permutation, or position lookup tables.
    void reference(U code,U target,int width,unordered_set<U>* occupied){
        for(auto y:direct){
            U w=code;
            for(int i=0;i<3;i++){
                State t=y;auto& m=moves[(w&15)^8];w>>=4;
                for(int j=0;j<60;j++)y[j]=t[m[j]];
            }
            Names x{};
            for(int j=36;j<60;j++){
                U b=block(target,j);
                check(!x[b]||x[b]==y[j],"direct partition");x[b]=y[j];
            }
            U g=normalize.at(x),i=lookup.at(x);
            for(auto& t:y)t=col[g][t];
            for(int j=36;j<60;j++)check(y[j]==labels[i][block(target,j)],"direct labels");
            Corner c;copy_n(y.begin(),24,c.begin());
            U h=mix(4096+cornerId.at(cornerCode(c)));
            for(U j=0;j<12;j++)h^=mix(256*j+y[24+j]);
            occupied[i].insert(((h>>(38-width))<<6)|(h&63));
        }
    }
    void runM(int width,const char* path){
        check(width>=20&&width<=31,"width");names();populate();
        ifstream f(path);U d,x,mass,n;
        while(f>>d>>x>>mass>>n){
            check(d<=8&&x<range&&mass&&n>1&&n<=128,"setup record");
            vector<State> paths;
            unordered_set<U> occupied[48];
            for(U j=0;j<n;j++){
                U a;check(bool(f>>hex>>a>>dec),"setup code");
                paths.push_back(setup(d,a,x));
                if(sample){check(d==3,"sample depth");reference(a,x,width,occupied);}
            }
            vector<L> bits(1ULL<<(width-6));
            L total=0;
            cout<<d<<" "<<x;
            for(U i=0;i<48;i++){
                fill(bits.begin(),bits.end(),0);
                for(auto& p:paths)mark(p,x,i,bits,width);
                U value=0;
                for(L b:bits)value+=__builtin_popcountll(b);
                if(sample){
                    check(value==occupied[i].size(),"different bin count");
                    for(U h:occupied[i])check((bits[h/64]>>(h%64))&1,"missing direct bin");
                }
                cout<<" "<<value;total+=value;
            }
            cout<<endl;
            cerr<<d<<" "<<x<<" "<<n<<" "<<total<<" "<<seconds()<<endl;
        }
        check(f.eof(),"setup input");
    }
};
int main(int argc,char** argv)try{
    check(argc==3||(argc==4&&string(argv[3])=="--sample"),"width, setup file, [--sample]");
    init();Bank bank;bank.sample=argc==4;bank.runM(stoi(argv[1]),argv[2]);
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
