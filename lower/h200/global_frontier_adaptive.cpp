// Independent CPU census of the winning return profiles. No route is
// added to another route for the same starting pattern and colour class.
// Input on stdin is global_frontier_overlap --colours.
#include "global_frontier.hpp"
using namespace frontier;
using Names=array<B,8>;           // one label per block, first occurrence order
using Values=array<B,48>;         // score ranks, one per relabelling class
using Scores=array<U,3>;
static constexpr U nil=~U(0);
struct Census {
    vector<U> spatial,pure,inv;
    vector<U> owner=vector<U>(range,nil),rep;
    vector<B> weight,dist;
    vector<array<B,4>> first=vector<array<B,4>>(P);
    map<Names,U> lookup;
    vector<Names> labels;
    vector<Scores> initial;
    vector<U> values{0};
    vector<S> cache=vector<S>(48*65536);
    vector<Values> permutations{Values{}};
    U block(U x,int site)const{
        int side=part(site);
        return 4*side+pat[side?x%P:x/P][where[site]];
    }
    int slot(U x,int b)const{
        int side=b/4;
        return slots[side][first[side?x%P:x/P][b%4]];
    }
    void groups(){
        for(U g=0;g<G;g++){
            bool fix=true,id=true;
            for(int i=0;i<60;i++){
                fix&=col[g][solved[pos[g][i]]]==solved[i];
                id&=pos[g][i]==i;
            }
            if(fix)spatial.push_back(g);
            if(id)pure.push_back(g);
        }
        check(pure.size()==12&&spatial.size()==48,"frame groups");
        for(U g:spatial){
            for(U j=0;j<48;j++){
                U h=spatial[j];bool id=true;
                for(int i=0;i<60;i++)id&=pos[h][pos[g][i]]==i;
                if(id)inv.push_back(j);
            }
        }
        check(inv.size()==48,"inverse actions");
        for(U i=0;i<P;i++)for(int j=11;j>=0;j--)first[i][pat[i][j]]=j;
    }
    void input(U home){
        map<string,Scores> totals;
        string label;U n;Scores m;
        while(cin>>label){
            check(label.size()==8&&bool(cin>>n>>m[0]>>m[1]>>m[2])&&n&&n<=C,"histogram");
            for(int j=0;j<3;j++)totals[label][j]+=n*m[j];
        }
        check(cin.eof()&&totals.size()==48,"profile count");
        for(auto& [name,v]:totals){
            Names x{};
            for(int j=0;j<8;j++){
                check('0'<=name[j]&&name[j]<='7',"colour");
                x[block(home,36+3*j)]=36+name[j]-'0';
            }
            for(U g:pure){
                Names y=x;
                for(auto& t:y)t=col[g][t];
                check(lookup.emplace(y,labels.size()).second,"distinct assignments");
            }
            labels.push_back(x);
            initial.push_back(v);
            values.insert(values.end(),v.begin(),v.end());
        }
        sort(values.begin(),values.end());
        values.erase(unique(values.begin(),values.end()),values.end());
        check(values.size()==25&&lookup.size()==576,"profile ranks");
    }
    // Number representatives by BFS. Every raw image stores its return
    // transformation to the representative. No precomputed orbits needed.
    void discover(U x,B depth){
        U id=rep.size();rep.push_back(x);dist.push_back(depth);U m=0;
        for(U j=0;j<48;j++){
            U y=sh[16][spatial[j]]->apply(x);
            if(owner[y]==nil){owner[y]=64*id+inv[j];m++;}
            check(owner[y]/64==id,"conflicting representatives");
        }
        check(m&&48%m==0,"orbit size");weight.push_back(m);
    }
    void orbits(U home){
        discover(home,0);
        for(U i=0;i<rep.size();i++)for(U m=0;m<16;m++){
            U y=sh[m][0]->apply(rep[i]);
            if(owner[y]==nil)discover(y,dist[i]+1);
        }
        check(rep.size()==4946728&&dist.back()==10&&weight[0]==1&&
              accumulate(weight.begin(),weight.end(),0ULL)==range,"orbit census");
    }
    // After turn m, g takes the raw result back to its representative y.
    // Pull the eight destination blocks through both site permutations.
    // Only the two permutations of four blocks and g affect label transport.
    const Values& action(U x,U m,U a,U y){
        U g=spatial[a],key=0;Names src{};
        for(int b=0;b<8;b++){
            U t=block(x,moves[m][pos[g][slot(y,b)]]);
            src[b]=t;key=4*key+t%4;
        }
        S& id=cache[(a<<16)|key];
        if(!id){
            Values v{};L bits=0;
            for(U j=0;j<48;j++){
                Names q;
                for(int b=0;b<8;b++)q[b]=col[g][labels[j][src[b]]];
                v[j]=lookup.at(q);bits|=1ULL<<v[j];
            }
            check(bits+1==(1ULL<<48)&&permutations.size()<65536,"class action");
            id=permutations.size();permutations.push_back(v);
        }
        return permutations[id];
    }
    map<U,array<U,48>> extra;
    void addForks(const char* path){
        ifstream f(path);U depth,x;
        while(f>>depth>>x){
            check(depth==3&&x<range,"three-turn input");
            U i=owner[x]>>6;
            check(dist[i]==3&&!extra.count(i),"duplicate pattern");
            array<U,48> z;
            for(auto& v:z){
                check(bool(f>>v)&&v>0,"class value");
                values.push_back(v);
            }
            for(U a=0;a<48;a++)if(sh[16][spatial[a]]->apply(x)==rep[i]){
                const auto& p=action(x,16,a,rep[i]);
                auto& dst=extra[i];
                for(int j=0;j<48;j++)dst[p[j]]=max(dst[p[j]],z[j]);
            }
        }
        sort(values.begin(),values.end());
        values.erase(unique(values.begin(),values.end()),values.end());
        check(f.eof()&&extra.size()==4&&values.size()<=256,"fork ranks");
    }
    void run(const char* path=nullptr){
        groups();U home=query(solved).second;
        input(home);orbits(home);
        if(path)addForks(path);
        cerr<<"orbits "<<rep.size()<<" "<<seconds()<<endl;
        vector<Values> v(rep.size()),w(rep.size());
        for(U d=0;d<=10;d++){
            L total=0,used=0;
            L bins[11][256]={};
            for(U i=0;i<rep.size()&&dist[i]<=d;i++){
                Values row=v[i];
                if(d)for(U m=0;m<16;m++){
                    U y=sh[m][0]->apply(rep[i]),ref=owner[y],r=ref>>6;
                    if(dist[r]>=d)continue;
                    const auto& p=action(rep[i],m,ref%64,rep[r]);
                    for(U j=0;j<48;j++)row[j]=max(row[j],v[r][p[j]]);
                }
                if(!i&&d<=2)for(U j=0;j<48;j++){
                    U z=initial[j][d];
                    B rank=lower_bound(values.begin(),values.end(),z)-values.begin();
                    row[j]=max(row[j],rank);
                }
                if(d==5&&extra.count(i))for(U j=0;j<48;j++){
                    U z=extra.at(i)[j];
                    B rank=lower_bound(values.begin(),values.end(),z)-values.begin();
                    row[j]=max(row[j],rank);
                }
                w[i]=row;
                for(B z:row){
                    check(z&&z<values.size(),"missing profile");
                    bins[dist[i]][z]+=weight[i];
                    used+=weight[i];total+=L(weight[i])*values[z];
                }
            }
            cerr<<d<<" "<<used<<" "<<total<<" "<<seconds()<<endl;
            if(d==10)for(U i=0;i<=10;i++)for(U z=1;z<values.size();z++)
                if(bins[i][z])cout<<i<<" "<<values[z]<<" "<<bins[i][z]<<"\n";
            v.swap(w);
        }
    }
};
#ifndef FRONTIER_ADAPTIVE_LIBRARY
int main(int argc,char** argv)try{
    check(argc<=2,"expected an optional file of merged profiles");
    init();Census c;c.run(argc==2?argv[1]:nullptr);
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
#endif
