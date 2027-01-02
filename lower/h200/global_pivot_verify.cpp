// Verify the saved cover directly with the 48 edge normalizers.
// No graph, rank function, or catalogue of representatives is needed.
#define FTO_EDGE_LIBRARY
#include "global_dominating.cpp"
#include <unordered_set>
static Edge step(const Edge& e,int m){
    Edge t;
    for(int j=0;j<12;j++)t[j]=e[turn[m][j]];
    return t;
}
int main(int argc,char** argv){
    bool triangles=argc==3&&string(argv[2])=="triangles";
    ensure(argc==2||triangles);
    for(int i=0;i<48;i++){
        read(pos[i]);
        for(int j=0;j<12;j++){read(col[i][j]);ensure(col[i][j][j]==0);}
    }
    for(auto& m:turn)read(m);
    if(triangles){
        for(int m=0;m<16;m++){
            ensure(step(turn[m],m)==turn[m^8]);
            for(auto& p:pos){
                bool found=false;
                for(auto& t:turn){
                    bool same=true;
                    for(int i=0;i<12;i++)same&=p[turn[m][i]]==t[p[i]];
                    found|=same;
                }
                ensure(found);
            }
        }
    }
    vector<Edge> seeds;
    unordered_set<long long> seen;
    ifstream file(argv[1]);string token;
    while(file>>token){
        auto x=parse(token);
        Edge y;
        for(int i=0;i<12;i++)y[x[i]]=i;
        y=canonical(y);
        ensure(x==canonical(x)&&x<=y);
        ensure(seen.insert(key(x)).second);
        seeds.push_back(x);
        if(y!=x){ensure(seen.insert(key(y)).second);seeds.push_back(y);}
    }
    ensure(file.eof());
    auto d0=seen.size();
    unordered_set<long long> selected;
    if(triangles)selected=seen;
    for(auto& x:seeds)for(int a=0;a<16;a++)seen.insert(key(canonical(step(x,a))));
    auto d1=seen.size();
    if(!triangles)for(auto& x:seeds)for(int a=0;a<16;a++){
        auto t=step(x,a);
        for(int b=0;b<16;b++)seen.insert(key(canonical(step(t,b))));
    }
    // Each row has first entry zero. Its 48 normalized images represent
    // a full symmetry orbit after restoring the 12 possible frame labels.
    long long population=0,incidence[4]={};
    for(auto value:seen){
        Edge x;
        for(int i=11;i>=0;i--){x[i]=value%16;value/=16;}
        int parity=0;
        for(int i=0;i<12;i++)for(int j=0;j<i;j++)parity^=x[j]>x[i];
        ensure(!parity&&canonical(x)==x);
        int h=0;
        for(int i=0;i<48;i++){
            auto& p=pos[i]; auto& c=col[i][x[p[0]]];
            bool fixes=true;
            for(int j=0;j<12;j++)fixes&=c[x[p[j]]]==x[j];
            h+=fixes;
        }
        ensure(h&&48%h==0);
        population+=576/h;
        if(triangles)for(int m=0;m<8;m++){
            int n=selected.count(key(x))+selected.count(key(canonical(step(x,m))))
                +selected.count(key(canonical(step(x,m+8))));
            ensure(n>0);
            incidence[n]+=576/h;
        }
    }
    if(triangles)cout<<"incidence "<<incidence[1]<<' '<<incidence[2]<<' '<<incidence[3]<<"\n";
    cout<<"edge_distance "<<d0<<" "<<d1-d0<<" "<<seen.size()-d1<<"\n";
    cout<<"even_permutations "<<population<<"\n";
    ensure(seen.size()==N&&population==239500800);
}
