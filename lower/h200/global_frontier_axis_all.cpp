// Independent static reconstruction of the first-block screen. Every
// populated nine-tile grid contributes once, regardless of tie order.
// Diffuse its aggregate counts towards ALL targets in one recurrence.
#define FRONTIER_AXIS_LIBRARY
#include "global_frontier_axis.cpp"

struct All : Axis {
    using Signed=vector<int64_t>;
    Signed rhs[5];
    L grids[10]{},costs[3]{};
    U normalizeBy[12]{};
    static constexpr L denominator=2520;  // lcm(1..9)
    void grid(U j,int a,int b){
        const auto& origin=seeds[j];
        U i=items[j].i;
        vector<S> masks(origin.size(),1);
        Grid index;
        for(int z=0;z<9;z++){
            int m=z%3==0?16:a+(z%3==1?8:0);
            int n=z/3==0?16:b+(z/3==1?8:0);
            U p=sh[m][0]->apply(sh[n][0]->apply(rep[i]));
            U code=owner[p],g=spatial[code%64];
            index[z]=code>>6;
            U r=priority[index[z]];
            if(!z||r==nil)continue;
            State t;
            for(U l=0;l<60;l++)t[l]=moves[n][moves[m][pos[g][l]]];
            auto& dest=seeds[r];
            for(U h=0;h<origin.size();h++){
                const auto& x=origin[h];
                U u=normalizeBy[col[g][x[t[24]]]-24];
                State y;
                for(int l=0;l<60;l++)y[l]=col[u][col[g][x[t[l]]]];
                if(binary_search(dest.begin(),dest.end(),y))masks[h]|=1U<<z;
            }
        }
        U freq[512]{};
        for(auto x:masks)freq[x]++;
        for(U x=1;x<512;x+=2)if(freq[x]){
            U size=__builtin_popcount(x);
            int64_t mass=weight[i]*L(freq[x])*(denominator/size);
            grids[size]+=mass;
            // No source rank tie break. Count one entire copy per grid.
            for(int z=0;z<9;z++){
                int c=2;
                for(int w=0;w<9;w++)if(x&(1<<w))c=min(c,distance(z,w));
                costs[c]+=mass;
                if(c==0)continue;
                // Numerator of M_axis^{-1} times a degree-c impulse.
                // Positive self coefficient, negative one-turn neighbours
                // and positive opposite-pair neighbours.
                rhs[c][index[z]]+=mass;
                rhs[c+1][index[z]]+=2*mass;
                rhs[c+2][index[z]]+=mass;
                for(int w=0;w<9;w++){
                    if(distance(z,w)==1){
                        rhs[c+1][index[w]]-=mass;
                        rhs[c+2][index[w]]-=mass;
                    }else if(z!=w)rhs[c+2][index[w]]+=mass;
                }
            }
        }
    }
    void all(U count,U weak){
        k=count;build(true);prepareMaps();load();
        upper.resize(rep.size());
        ifstream f("catalog-rank",ios::binary);
        for(U i=0;i<rep.size();i++){
            U t[8];read(f,t);check(t[0]==rep[i],"rank");upper[i]=t[4];
        }
        input();
        for(U l=0;l<12;l++){
            U matches=0;
            for(U g:pure)if(col[g][l+24]==24){normalizeBy[l]=g;matches++;}
            check(matches==1,"renaming");
        }
        const U n=rep.size();
        for(auto& v:rhs)v.resize(n);
        Row sum(n);L seedsTotal=0;
        for(U j=1;j<=k;j++){
            for(auto [a,b]:{pair<int,int>{7,0},{6,1},{3,2},{5,4}})grid(j,a,b);
            U i=items[j].i;
            sum[i]=items[j].n;seedsTotal+=sum[i]*weight[i];
            if(j%256==0)cerr<<"grid "<<j<<" "<<seconds()<<endl;
        }
        check(costs[0]==4*denominator*seedsTotal,"grid origins");
        L num=0;
        for(U i=1;i<=9;i++){
            check(grids[i]%denominator==0,"grid multiplicity");
            num+=grids[i];
        }
        check(9*num==costs[0]+costs[1]+costs[2],"grid mass");
        for(auto& val:costs){
            check(val%denominator==0,"cost multiplicity");val/=denominator;
        }
        for(auto& v:rhs)for(U i=0;i<n;i++){
            int64_t divisor=denominator*weight[i];
            check(v[i]%divisor==0,"fractional coefficient");
            v[i]/=divisor;
        }
        Row u(n),v(n),w(n),z(n),next(n);
        for(int d=1;d<=12;d++){
            for(U i=0;i<n;i++){
                I val=d<=4?rhs[d][i]:0;
                val+=12*I(z[i])-12*I(w[i])-13*I(v[i])-2*I(u[i]);
                for(U j=0;j<16;j++){
                    U t=graph[i][j];val+=I(u[t])+v[t]-v[graph[i][j+16]];
                }
                check(val>=0&&val+sum[i]<(I(1)<<64),"diffusion");
                next[i]=L(val);sum[i]+=L(val);
            }
            z.swap(w);w.swap(v);v.swap(u);u.swap(next);
        }
        I totalPaths=0,loss=0;U low=0,missing=0;
        for(U i=0;i<n;i++){
            totalPaths+=I(weight[i])*sum[i];
            if(sum[i]<perPair){
                missing+=weight[i];loss+=I(weight[i])*(perPair-sum[i]);
            }
            if(sum[i]<sum[low])low=i;
        }
        for(int d=0;d<12;d++)
            unrestricted[d]=upto[d]-(d?4*unrestricted[d-1]:0)-(d>1?4*unrestricted[d-2]:0);
        check(totalPaths==seedsTotal+I(costs[1])*unrestricted[11]+I(costs[2])*unrestricted[10],
              "global continuation count");
        cout<<k<<" "<<seedsTotal<<" "<<num/denominator<<" "<<costs[1]<<" "<<costs[2]<<" "
            <<dec(totalPaths)<<" "<<weak<<" "<<sum[owner.at(weak)>>6]<<" "<<rep[low]<<" "
            <<sum[low]<<" "<<missing<<" "<<dec(loss)<<endl;
        cerr<<"done "<<seconds()<<endl;
    }
};
int main(int argc,char** argv)try{
    check(argc==3,"expected count and target");
    init();All c;c.all(stoul(argv[1]),stoul(argv[2]));
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
