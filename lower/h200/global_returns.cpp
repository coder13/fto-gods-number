// Join different corner endpoints in the same body. This produces only
// positive candidates. A missed collision cannot certify a lower bound.
#define PACKED_LIBRARY
#include "twist_packed.cpp"
#include <tuple>

static Corner inv[C];
static S rep[C];
static U root;
static void quotient(){
    root=edgeOf(control[0]);
    check(orderH[root]==48,"solved stabilizer");
    // The corner action is regular. Build its inverse site permutation.
    S id=pack(solved)>>48;
    vector<S> q{id};
    array<bool,C> seen{};
    seen[id]=true;
    iota(inv[id].begin(),inv[id].end(),0);
    for(size_t j=0;j<q.size();j++){
        S i=q[j];rep[i]=i;
        for(auto g:ties[root]){
            check(centre[16][g](pack(solved))==(pack(solved)&MASK),"root colour");
            rep[i]=min(rep[i],symCorner[g][i]);
        }
        for(int m=0;m<16;m++){
            S k=moveCorner[m][i];
            Corner t;
            for(int l=0;l<24;l++)t[l]=moves[m^8][inv[i][l]];
            if(!seen[k]){seen[k]=true;inv[k]=t;q.push_back(k);}
            check(inv[k]==t,"corner action not regular");
        }
    }
    check(q.size()==C,"incomplete corner action");
}
using Hit=tuple<int,U,L,L,S,int>; // total, edge, first, second, transporter, first depth
static Hit best[C];
static L collisions;
static void offer(U e,L x,L y,S g,int d,int r){
    // x and g(y) agree everywhere except the corners. Normalize the
    // path from x to a solved frame by a site rotation to solved.
    S a=x>>48,b=symCorner[g][y>>48];
    if(a==b)return;
    collisions++;
    Corner z;
    for(int i=0;i<24;i++)z[i]=corners[b][inv[a][i]];
    S i=cornerId.at(cornerCode(z));
    check(corners[i]==z,"corner product");
    auto& t=best[rep[i]];
    Hit h{d+r,e,x,y,g,d};
    if(!get<0>(t)||h<t)t=h;
}
struct Entry{L label,v; S g; int depth;};
static void joinBucket(U e,int d,const Bucket& next,const Bucket& prev){
    if(next.empty())return;
    static vector<Entry> rows;
    rows.clear();
    for(int r:{d,d-1})for(auto y:(r==d?next:prev)){
        rows.push_back({y&MASK,y,0,r});
        for(S g:ties[e])rows.push_back({centre[16][g](y),y,g,r});
    }
    sort(rows.begin(),rows.end(),[](auto& a,auto& b){return a.label<b.label;});
    for(size_t j=0,k;j<rows.size();j=k){
        k=j+1;
        while(k<rows.size()&&rows[k].label==rows[j].label)++k;
        for(size_t s=j;s<k;s++)if(!rows[s].g)for(size_t t=j;t<k;t++){
            auto a=rows[s],b=rows[t];
            if(a.depth==d||b.depth==d)offer(e,a.v,b.v,b.g,a.depth,b.depth);
        }
    }
}
static void path(ofstream& f,const vector<Layer>& hist,int d,U e,L v){
    for(;;){
        f<<" "<<e<<" "<<v;
        if(!d)return;
        --d;
        bool found=false;
        for(auto a:incoming[e]){
            for(L x:hist[d][a.from])if(transport<false>(e,x,a)==v){
                e=a.from;v=x;found=true;break;
            }
            if(found)break;
        }
        check(found,"no parent");
    }
}
int main(int argc,char** argv){
    check(argc==2,"radius 1..10");
    int depth=stoi(argv[1]);threads=1;
    check(depth>0&&depth<=10,"bad depth");
    ifstream f("model",ios::binary);
    read(f,solved);read(f,D);read(f,moves);read(f,corners);
    for(int g=0;g<G;g++){read(f,pos[g]);read(f,col[g]);}
    for(U i=0;i<N;i++){read(f,edges[i]);read(f,orderH[i]);}
    read(f,control);check(f.peek()==EOF,"model tail");
    buildMoves();buildGraph();quotient();
    vector<Layer> hist(depth);
    hist[0].resize(N);
    hist[0][root].push_back(pack(control[0]));
    Bucket out;
    Keys seen;
    for(int d=1;d<=depth;d++){
        L count=0;
        if(d<depth)hist[d].resize(N);
        for(U e=0;e<N;e++){
            auto& last=hist[d-1];
            size_t n=0;
            for(auto a:incoming[e])n+=last[a.from].size();
            if(!n)continue;
            seen.clear(n+last[e].size()+(d>1?hist[d-2][e].size():0));
            out.clear();
            if(d>1)for(L x:hist[d-2][e])seen.insert(x);
            for(L x:last[e])seen.insert(x);
            for(auto a:incoming[e])for(L x:last[a.from]){
                L v=transport<false>(e,x,a);
                if(seen.insert(v))out.push_back(v);
            }
            count+=out.size();
            joinBucket(e,d,out,last[e]);
            if(d<depth)hist[d][e]=out;
        }
        int found=0;
        ofstream file("pairs"+to_string(d));
        for(S i=0;i<C;i++){
            auto [total,e,x,y,g,l]=best[i];
            if(!total)continue;
            found++;
            file<<i<<" "<<g<<" "<<l<<" "<<(total-l);
            path(file,hist,l,e,x);path(file,hist,total-l,e,y);file<<"\n";
        }
        file.close();check(bool(file),"output failure");
        cout<<d<<" shell "<<count<<" collisions "<<collisions<<" orbits "<<found<<" sec "<<seconds()<<endl;
    }
}
