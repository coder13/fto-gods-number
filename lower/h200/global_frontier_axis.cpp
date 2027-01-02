// Charge one continuation per (axis, first block endpoint) across all
// eligible prefix states. The grid of an opposite pair has nine tiles.
// Each tile is either a seed or one or two moves away from a seed.
#define FRONTIER_CATALOG_LIBRARY
#include "global_frontier_catalog.cpp"

struct Axis : Catalog {
    struct Item {U i,n;I score;};
    vector<Item> items{{0,0,0}};
    vector<U> priority;
    vector<vector<State>> seeds;
    using Grid=array<U,9>;
    struct Volume { I all=0,weak=0; };
    vector<Volume> before,delta;
    U k,target;
    L unrestricted[12]{},lookups=0,positive=0;
    // At fixed axis and distance there are at most four tied origins.
    static constexpr int scale=12;
    static int distance(int a,int b){return (a/3!=b/3)+(a%3!=b%3);}
    void input(){
        string label,cap;U limit,p,mass,raw,f,u8,u9,n9,d,n;
        check(bool(cin>>label>>limit>>cap>>p)&&label=="limit","rank header");
        priority.assign(rep.size(),nil);
        while(cin>>p>>mass>>raw>>f>>u8>>u9>>n9>>d>>n){
            U i=owner.at(p)>>6;
            check(rep[i]==p&&weight[i]==mass&&dist[i]==d&&priority[i]==nil,"orbit");
            check(n9<=n&&n<=min({raw,u8,u9}),"rank bounds");
            priority[i]=0;
            items.push_back({i,n,I(n)*mass*(upto[12]+I(range/4)*f)});
        }
        check(cin.eof()&&items.size()==4098&&limit==4096&&k>=1&&k<items.size(),"input size");
        sort(items.begin()+1,items.end(),[&](const Item& a,const Item& b){
            return a.score==b.score?rep[a.i]<rep[b.i]:a.score>b.score;
        });
        priority.assign(rep.size(),nil);
        seeds.resize(k+1);
        for(U j=1;j<=k;j++){
            U i=items[j].i;
            priority[i]=j;
            check(countAt(i)==items[j].n,"reconstructed prefixes");
            seeds[j].assign(hits.begin(),hits.end());
        }
        eight=Layer{};
        cerr<<"prefixes "<<seconds()<<endl;
    }
    // Pull out the first block on this axis. A continuation either
    // avoids the axis initially, or makes one of the eight nontrivial
    // changes and then avoids it. Length zero is included.
    void axis(U rank,U a,U b){
        U i=items[rank].i;
        Grid index,order;
        array<State,9> perm;
        array<U,9> undo;
        array<L,9> avoid[12]{};
        array<U,512> freq{};
        vector<S> mask(seeds[rank].size(),1);
        for(U z=0;z<9;z++){
            int m=z/3?a+8*(z/3-1):16,n=z%3?b+8*(z%3-1):16;
            U p=sh[n][0]->apply(sh[m][0]->apply(rep[i]));
            U code=owner[p],h=code%64;
            index[z]=code>>6;
            order[z]=priority[index[z]];
            undo[z]=inv[h];
            for(U l=0;l<60;l++)perm[z][l]=moves[m][moves[n][pos[spatial[h]][l]]];
            if(!z||order[z]==nil)continue;
            auto& dest=seeds[order[z]];
            auto& src=seeds[rank];auto& t=perm[z];
            lookups+=src.size();
            for(U j=0;j<src.size();j++){
                auto& x=src[j];auto& c=paint[undo[z]][x[t[24]]-24];
                State y;for(int l=0;l<60;l++)y[l]=c[x[t[l]]];
                if(j==0)audit(y,rep[index[z]]);
                if(binary_search(dest.begin(),dest.end(),y)){
                    mask[j]|=1U<<z;positive++;
                }
            }
        }
        check(index[0]==i&&order[0]==rank,"grid origin");
        for(auto m:mask)freq[m]++;
        for(int d=0;d<=11;d++)for(int z=0;z<9;z++){
            I v=hard[d][index[z]];
            for(int w=0;w<9;w++){
                int cost=distance(z,w);
                if(cost&&cost<=d)v-=avoid[d-cost][w];
            }
            check(v>=0&&v<=unrestricted[d],"axis continuation");
            avoid[d][z]=L(v);
        }
        for(int z=1;z<9;z++){
            int cost=distance(0,z);
            L all=unrestricted[12-cost],weak=avoid[12-cost][z];
            I mass=I(scale)*weight[i]*items[rank].n;
            before[rank].all+=mass*all;
            before[rank].weak+=mass*weak;
            for(U bits=1;bits<512;bits+=2)if(freq[bits]){
                // Among equally close origins, count only the first
                // rank. Within that orbit divide ties symmetrically.
                U start=rank,end=nil,ties=1;
                for(U w=1;w<9;w++)if(bits&(1U<<w)){
                    int at=distance(z,w);
                    if(at<cost)end=min(end,order[w]);
                    if(at==cost){
                        start=min(start,order[w]);
                        if(order[w]==rank)ties++;
                    }
                }
                if(start!=rank||end<=rank)continue;
                check(ties<=4&&scale%ties==0,"tie count");
                I times=I(scale/ties)*freq[bits]*weight[i];
                delta[rank].all+=times*all;delta[rank].weak+=times*weak;
                if(end!=nil){
                    delta[end].all-=times*all;delta[end].weak-=times*weak;
                }
            }
        }
    }
    void run(U count,U weak){
        k=count;build(true);prepareMaps();load();
        upper.resize(rep.size());
        ifstream file("catalog-rank",ios::binary);
        for(U i=0;i<rep.size();i++){
            U r[8];read(file,r);check(r[0]==rep[i],"catalogue");upper[i]=r[4];
        }
        input();
        target=owner.at(weak)>>6;
        check(rep[target]==weak,"weak representative");
        layers(true,target);
        for(int d=0;d<12;d++)
            unrestricted[d]=upto[d]-(d?4*unrestricted[d-1]:0)-(d>1?4*unrestricted[d-2]:0);
        before.resize(k+1);delta.resize(k+1);
        Volume plain,reduced;
        vector<pair<int,int>> axes;
        for(int a=0;a<8;a++)for(int b=a+1;b<8;b++)if(allow[a][b]&&!allow[b][a])
            axes.emplace_back(a,b);
        check(axes.size()==4,"axes");
        for(U j=1;j<=k;j++){
            U i=items[j].i;
            I mass=I(scale)*weight[i]*items[j].n;
            // The empty suffix is charged once across all four axes.
            before[j].all+=mass;delta[j].all+=mass;
            if(i==target){before[j].weak+=mass;delta[j].weak+=mass;}
            for(auto [a,b]:axes)axis(j,a,b);
            check(before[j].all==mass*upto[12]&&before[j].weak==mass*hard[12][i],"plain count");
            plain.all+=before[j].all;plain.weak+=before[j].weak;
            reduced.all+=delta[j].all;reduced.weak+=delta[j].weak;
            U divisor=weight[target]*scale;
            check(reduced.all%scale==0&&reduced.weak%divisor==0&&plain.weak%divisor==0,"mass");
            check(reduced.all<=plain.all&&reduced.weak<=plain.weak,"monotonic ceiling");
            cout<<j<<" "<<rep[i]<<" "<<dec(plain.all/scale)<<" "<<dec(plain.weak/divisor)
                <<" "<<dec(reduced.all/scale)<<" "<<dec(reduced.weak/divisor)<<"\n";
            if(j%128==0){cout.flush();cerr<<"rank "<<j<<" "<<lookups<<" "<<positive<<" "<<seconds()<<endl;}
        }
        check(bool(cout),"write");
        cerr<<"done "<<k<<" "<<lookups<<" "<<positive<<" "<<seconds()<<endl;
    }
};
#ifndef FRONTIER_AXIS_LIBRARY
int main(int argc,char** argv)try{
    check(argc==3,"expected count and target");
    init();Axis c;c.run(stoul(argv[1]),stoul(argv[2]));
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
#endif
