// Count short normal words ending in B by their exact projected return.
// Join over the 246400 edge classes before checking centre conditions.
#define EDGE_LIBRARY
#include "edge.cpp"
using Site=array<uint8_t,36>;
Site mv[16],rotInv[4][4],ident;
int colours[36];
struct Half {Site x; int last,first;};
struct Row {
    uint64_t all=0,core=0,keepB=0,keepA=0,zero=0,pair=0,both=0;
    uint64_t coreA=0,corePair=0,exactK=0,exactPair=0;
    uint64_t fixed=0,loose=0,coreFixed=0,coreLoose=0,pairs=0,corePairs=0,properB=0;
    uint64_t subsets[16]{};
};
Row row[13];
vector<bool> validB(1<<24);
vector<bool> matching(1<<24);
uint32_t colB(const Site& p){
    unsigned h=0;
    for(int i=24;i<36;i++)h=(h<<2)|colours[p[i]];
    return h;
}
Site mul(const Site& u,const Site& v){
    Site p;
    for(int i=0;i<36;i++)p[i]=u[v[i]];
    return p;
}
Site inverse(const Site&p){
    Site v{};
    for(int j=0;j<36;j++)v[p[j]]=j;
    return v;
}
uint64_t edgeKey(const Site& p){
    Edge e{};
    copy_n(p.begin(),12,e.begin());
    return key(e);
}
bool inV(const Site& p){
    int odd=0;
    for(int j=24;j<36;j+=2){
        if((p[j]^1)!=p[j+1])return false;
        for(int i=24;i<j;i+=2)odd^=p[i]>p[j];
    }
    return !odd;
}
void setup(){
    for(int j=0;j<36;j++)ident[j]=j;
    Site rotations[12];
    cin.read((char*)mv,sizeof(mv));
    cin.read((char*)rotations,sizeof(rotations));
    for(int j=0;j<36;j++)if(!(cin>>colours[j]))throw runtime_error("missing model");
    bool seen[4][4]={};
    for(auto p:rotations){
        auto i=p[0]/3,j=p[3]/3;
        insist(i!=j&&!seen[i][j]&&edgeKey(p)==edgeKey(ident));
        seen[i][j]=true;
        rotInv[i][j]=inverse(p);
    }
    vector<Site> q{ident};
    validB[colB(ident)]=true;
    for(size_t i=0;i<q.size();i++)for(int f:{0,1,2,5}){
        auto p=mul(q[i],mv[f]);
        auto k=colB(p);
        if(!validB[k]){validB[k]=true;q.push_back(p);}
    }
    insist(q.size()==11520);
    matching=validB;
    for(auto p:q){
        swap(p[24],p[26]);swap(p[25],p[27]);
        matching[colB(p)]=true;
    }
    insist(count(matching.begin(),matching.end(),true)==23040);
}
// p = u v^-1 r^-1. For a matching edge key, r is unique.
void classify(int d,bool core,const Site& u,const Site& vi){
    auto &z=row[d];
    z.all++;
    const auto &ri=rotInv[u[vi[0]]/3][u[vi[3]]/3];
    Site p;
    unsigned mask=0;
    for(int j=12;j<24;j++){
        p[j]=u[vi[ri[j]]];
        if(p[j]/3!=j/3)mask|=1u<<(j/3-4);
    }
    for(int j=24;j<36;j++)p[j]=u[vi[ri[j]]];
    auto bcode=colB(p);
    bool b=validB[bcode], bb=matching[bcode];
    bool two=__builtin_popcount(mask)<=2;
    z.keepB+=b;z.keepA+=!mask;z.zero+=!mask&&b;
    z.pair+=two&&b;z.both+=two;
    z.subsets[mask]+=b;
    unsigned q[4]{};
    for(int j=0;j<12;j++)q[j/3]|=1u<<((p[j+12]-12)/3);
    bool fixed=(mask!=15), loose=fixed, paired=false;
    for(int j=0;j<4;j++){
        if((q[j]&(q[j]-1))==0)loose=true;
        if(j==0)continue;
        unsigned m=q[0]|q[j], block=1u|(1u<<j);
        if(m==block)paired=true;
        if(m==block||m==(15^block))fixed=true;
        if(__builtin_popcount(m)==2)loose=true;
    }
    z.fixed+=fixed&&bb;z.loose+=loose&&bb;z.pairs+=paired&&b;z.properB+=bb;
    if(core){
        z.core++;z.coreA+=!mask;z.corePair+=two;
        z.coreFixed+=fixed;z.coreLoose+=loose;z.corePairs+=paired;
        if(two&&b&&inV(p)){
            unsigned changed=0;
            for(int j=0;j<12;j++){
                p[j]=u[vi[ri[j]]];
                insist(p[j]/3==j/3);
                if(p[j]+12!=p[j+12])changed|=1u<<(j/3);
            }
            z.exactK+=changed==0;
            z.exactPair+=__builtin_popcount(changed)<=2;
        }
    }
}
bool allowed(int left,int right){
    return left!=right && (A(left)||opposite[left]!=right);
}

template<class Action>
void generate(const Site& s,int first,int last,int depth,bool reverse,Action& emit){
    if(!depth){emit(s,first,last);return;}
    for(int i=0;i<16;i++){
        int f=i%8;
        if(last<0){if(reverse&&A(f))continue;}
        else if(!(reverse?allowed(f,last):allowed(last,f)))continue;
        generate(mul(s,mv[i]),first<0?f:first,f,depth-1,reverse,emit);
    }
}
void counts(int d){
    unordered_map<uint64_t,vector<Half>> left;
    auto add=[&](const Site& p,int first,int last){
        left[edgeKey(p)].push_back({p,last,first});
    };
    generate(ident,-1,-1,d/2,false,add);
    auto join=[&](const Site& v,int,int last){
        auto iter=left.find(edgeKey(v));
        if(iter==left.end())return;
        auto vi=inverse(v);
        for(auto &u:iter->second){
            if(u.last>=0&&!allowed(u.last,last))continue;
            classify(d,u.first<0||!A(u.first),u.x,vi);
        }
    };
    generate(ident,-1,-1,d-d/2,true,join);
    auto &r=row[d];
    cout<<d<<" "<<r.all<<" "<<r.core<<" "<<r.keepB<<" "<<r.keepA<<" "<<r.zero
        <<" "<<r.pair<<" "<<r.both<<" "<<r.coreA<<" "<<r.corePair<<" "<<r.exactK<<" "<<r.exactPair;
    for(int j:{3,5,6,9,10,12})cout<<" "<<r.subsets[j];
    cout<<" "<<r.fixed<<" "<<r.loose<<" "<<r.coreFixed<<" "<<r.coreLoose
        <<" "<<r.pairs<<" "<<r.corePairs<<" "<<r.properB;
    cout<<endl;
}
// In the extension on triples 0 and 1 the remaining two triples must
// rotate cyclically. These six inverse entries are a complete edge key.
uint32_t pairKey(const Site& v){
    uint32_t code=0;
    for(int j:{6,9}){
        int k=min_element(v.begin()+j,v.begin()+j+3)-(v.begin()+j);
        for(int t=0;t<3;t++)code=16*code+v[j+(k+t)%3];
    }
    return code;
}
void joint(int d){
    unordered_map<uint32_t,vector<Half>> left;
    auto add=[&](const Site& p,int first,int last){
        left[pairKey(inverse(p))].push_back({p,last,first});
    };
    generate(ident,-1,-1,d/2,false,add);
    uint64_t e=0,a=0,b=0,core=0,label=0;
    auto join=[&](const Site& v,int,int last){
        auto vi=inverse(v);
        for(int i=0;i<4;i++)for(int j=0;j<4;j++)if(i!=j){
            Site w=mul(vi,rotInv[i][j]);
            auto iter=left.find(pairKey(w));
            if(iter==left.end())continue;
            for(auto &u:iter->second){
                if(u.last>=0&&!allowed(u.last,last))continue;
                ++e;
                Site p=mul(u.x,w);
                bool good=true,align=true;
                for(int t=6;t<12;t++){
                    insist(p[t]/3==t/3);
                    good&=(p[12+t]/3==(12+t)/3);
                    align&=(p[12+t]==12+p[t]);
                }
                if(!good)continue;
                ++a;
                if(!validB[colB(p)])continue;
                ++b;
                if(u.first<0||!A(u.first)){++core;label+=align&&inV(p);}
            }
        }
    };
    generate(ident,-1,-1,d-d/2,true,join);
    cout<<d<<" "<<e<<" "<<a<<" "<<b<<" "<<core<<" "<<label<<endl;
}
int main(int argc,char**argv){
    insist(argc==2||(argc==3&&string(argv[2])=="joint"));
    int n=stoi(argv[1]);insist(n>=1&&n<=12);
    setup();
    for(int d=1;d<=n;d++)if(argc==3)joint(d);else counts(d);
}
