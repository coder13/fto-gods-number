// Sample destination classes only. No assumption on untested classes.
int stride8=0;
struct Parent8 {State y;int mask;};
vector<vector<Parent8>> source8[2];
bool selected8(int i){return stride8&&mass[i]==48&&i%stride8==0;}
State undoSite[48],undoColour[48];
void countEight(int i,const array<int,32>& adj,Ax& v,Ax& valid){
    struct Endpoint {State y;int axis;};
    vector<Endpoint> arrivals;
    Ax control={};
    for(int a=0;a<4;a++)for(int m=0;m<8;m++){
        int j=adj[8*a+m],g=j%48;
        auto &p=undoSite[g];auto &c=undoColour[g];
        Row e=mul(rep[i],layer[a][m]);
        // p maps representative to physical. Find the pure frame correction.
        int first=c[24+rep[j/48][p[24]-24]]-24;
        const State *fix=nullptr;
        for(auto &r:colour)if(r[24+first]==24+e[0]){assert(!fix);fix=&r;}
        assert(fix);
        State back;
        for(int k=0;k<60;k++)back[block[a][m][k]]=p[k];
        for(auto &src:source8[m<4][j/48]){
            if(src.mask>>act[g].axis[a]&1)continue;
            State y;
            for(int k=0;k<60;k++)y[k]=(*fix)[c[src.y[back[k]]]];
            for(int k=0;k<12;k++)assert(y[24+k]==24+rep[i][k]);
            arrivals.push_back({y,a});control[a]++;
        }
    }
    assert(control==v);
    sort(arrivals.begin(),arrivals.end(),[](auto& x,auto& y){return x.y<y.y;});
    v={};valid={};
    for(size_t l=0,r;l<arrivals.size();l=r){
        int mask=0;
        for(r=l;r<arrivals.size()&&arrivals[l].y==arrivals[r].y;r++)mask|=1<<arrivals[r].axis;
        for(int a=0;a<4;a++)if(!(mask>>a&1))valid[a]++;
        if(!(mask&(mask-1)))v[__builtin_ctz(mask)]++;
    }
}
