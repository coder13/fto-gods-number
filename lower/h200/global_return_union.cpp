// Add a single shortest body route per family. The unexpanded part of
// each tree is disjoint from the prior census, even its inverse-only rows.
#define FTO_REFRESH_LIBRARY
#include "global_refresh.cpp"
#include <set>
#include <unordered_set>
struct HashBody{
    size_t operator()(const Body& b)const{
        L h=0;
        for(B x:b)h=(h^x)*0x100000001b3ULL;
        return h^(h>>32);
    }
};
struct Node{Body b;unsigned parent;U g;B m;};
static unordered_set<Body,HashBody> previous,assigned;
static L extraFamilies,extraOrbits;
static void grow(const char* file,int radius,bool dense){
    string tag,raw,s;
    ifstream in(file);
    check(bool(in>>tag>>raw)&&tag=="FTO1","input ledger");
    auto b=readhex<36>(raw);
    check(canon(b).first==b,"noncanonical root");
    Mask cost;
    for(U i=0;i<N;i++){
        check(bool(in>>s),"short ledger");
        size_t n=s=="-"?0:s.size();
        check(n<=21,"long solution");
        cost[i]=n;
        // Replay directly without changing baseline masks.
        Row x,y;
        copy(corners[i].begin(),corners[i].end(),x.begin());
        copy(b.begin(),b.end(),x.begin()+24);
        for(size_t j=0;j<n;j++){
            auto m=string("0123456789abcdef").find(s[j]);
            check(m<16,"bad move");
            for(int k=0;k<60;k++)y[k]=x[moves[m][k]];
            x=y;
        }
        check(find(begin(frames),end(frames),x)!=end(frames),"root replay");
    }
    check(!(in>>s),"trailing data");
    vector<Node> q{{b,0,0,0}};
    unordered_set<Body,HashBody> seen{b};
    size_t first=0;
    for(int d=0;d<=radius;d++){
        const size_t end=q.size();
        L overlaps=0,special=0,skipped=0,simple=0;
        vector<U> offer;
        for(U i=0;i<N;i++)if(cost[i]+d<=23)offer.push_back(i);
        check(!offer.empty(),"empty offer");
        for(size_t j=first;j<end;j++){
            Body x=q[j].b;
            if(d<radius)for(B m=0;m<16;m++){
                auto [k,g]=canon(moved(x,m));
                if(seen.insert(k).second)q.push_back({k,unsigned(j),g,m});
            }
            if(!assigned.insert(x).second){skipped++;continue;}
            auto h=stabilizer(x);
            bool overlap=previous.count(x);
            if(overlap)overlaps++;
            else if(h.size()!=1||offer.size()>=N-128)special++;
            else{
                simple++;
                // Every edge of the route is a bijection on 11,520
                // corners. A trivial stabilizer leaves no aliases.
                if(!dense){
                    check(offer.size()<N-128,"would affect near-complete list");
                    extraFamilies++;extraOrbits+=offer.size();
                    continue;
                }
            }
            vector<U> image=offer;
            vector<size_t> route;
            for(size_t k=j;k;k=q[k].parent)route.push_back(k);
            check(int(route.size())==d,"route");
            for(auto it=route.rbegin();it!=route.rend();++it){
                auto& a=q[*it];
                for(auto& i:image)i=act[a.g][turns[a.m][i]];
            }
            auto& mask=bank[x].flags;
            for(U i:image)mask[i]|=1;
            closeMask(mask,h);
        }
        cout<<"level "<<file<<" "<<d<<" bodies "<<end-first<<" offered "<<offer.size()
            <<" prior "<<overlaps<<" other_root "<<skipped<<" special "<<special<<" simple "<<simple<<endl;
        check(end-first==overlaps+skipped+special+simple,"route counts");
        first=end;
    }
}
int main(int argc,char** argv){
    bool control=argc==4&&string(argv[3])=="control";
    check(argc==3||control,"radius and dense flag, optional control");
    int radius=stoi(argv[1]),dense=stoi(argv[2]);
    check(radius>=0&&radius<=7&&(dense==0||(dense==1&&radius<=5)),"limits");
    if(control){
        check(radius<=5,"control size");
        model();
        // Exercise one inverse-only key and one forward key in a
        // miniature union. No control file is used as puzzle evidence.
        Body x;copy_n(solved.begin()+24,36,x.begin());
        for(int m:{0,2,5,3})x=moved(x,m);
        rev.push_back({canon(x).first,0});
        auto p=plan(moved(x,1));
        mark(p,0,1);closeAll();
    }else refresh(false);
    for(auto& x:rev)previous.insert(x.body);
    for(auto& x:bank)previous.insert(x.first);
    grow("neighbor.txt",3,dense);
    grow("returns.txt",radius,dense);
    grow("anchor.txt",min(radius,6),dense);
    mergeInverse();
    cout<<"disjoint "<<extraFamilies<<" 0 "<<extraOrbits*48<<" "<<extraOrbits<<endl;
}
