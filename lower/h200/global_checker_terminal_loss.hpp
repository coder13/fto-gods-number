// Only actual multi-arrival terminal cosets are sent by the Python generator.
struct Arrival { int axis,d; Row back;int corner=-1; };
vector<vector<Arrival>> groups;
int bside=-1;
Row invertEdge(Row x){Row y;for(int i=0;i<12;i++)y[x[i]]=i;return y;}
void readGroups(){
    int n;cin>>n;assert(cin);
    groups.resize(n);
    for(auto &group:groups){
        int size;cin>>size;group.resize(size);
        for(auto &x:group){
            int face;cin>>face>>x.d;
            x.axis=-1;
            for(int a=0;a<4;a++)for(int m=0;m<4;m++)
                if(block[a][m]==nativeTurns[face]){
                    x.axis=a;assert(bside<0||bside==1-m/2);bside=1-m/2;
                }
            assert(x.axis>=0);
            for(auto &v:x.back)cin>>v;
            x.back=invertEdge(x.back);
        }
    }
    assert(cin);
}
#include "global_checker_terminal_six.hpp"
vector<Ax> before[3];
U loss(Row target,int s,int exits){
    if(s!=bside){
        int g=0;while(!act[g].flip)g++;
        target=mul(target,act[g].site);
    }
    bool longer=!six.empty()&&!(stride8&&exits==2);
    int start=(exits==2?8:9)-int(longer);
    int price=exits==2&&longer?1:exits;
    map<Row,int> trits;
    for(int t=0;t<81;t++)trits[tail[bside][t].back]=t;
    U saved=0;
    // Precompute slot losses independent of destination. Within one coset
    // corner and edge jointly determine the entire labelled permutation.
    struct Charge{array<unsigned char,12> undo;array<unsigned,4> cuts;};
    static vector<Charge> charges[3];
    if(charges[price].empty()){
    for(auto &group:(longer?six:groups)){
        // For each available trit after the first arrival, align all others.
        vector<int> copies;
        for(size_t i=0;i<group.size();i++){
            int earlier=0;auto &x=group[i];
            for(size_t k=0;k<group.size();k++){
                auto &y=group[k];
                if(x.corner>=0&&x.corner==y.corner&&x.back==y.back&&
                   (y.d<x.d||(y.d==x.d&&k<i)))earlier|=1<<y.axis;
            }
            copies.push_back(earlier);
        }
        int h=longer&&PairTail::enabled&&group.size()==2?PairTail::relative(group[0].corner,group[1].corner):-1;
        for(auto &tr:tail[bside]){
            int codes[2]={};
            Row undo=mul(tr.back,group[0].back);

            Ax excluded={},duplicates={};U total=0;int i=0;
            for(auto &x:group){
                int t=trits.at(mul(undo,invertEdge(x.back)));
                if(h>=0)codes[i]=4*t+max(0,start+x.d+exits-12);
                auto &ball=tail[bside][t].ball;
                U count=ball[max(0,start+x.d+exits-12)];
                excluded[x.axis]+=count;total+=count;
                int prev=copies[i++];
                if(prev)for(int a=0;a<4;a++)if(a!=x.axis&&(prev&~(1<<a)))duplicates[a]+=count;
            }
            Charge c{};copy(undo.begin(),undo.end(),c.undo.begin());
            for(int a=0;a<4;a++){
                U gross=total-excluded[a];
                assert(gross>=duplicates[a]);
                c.cuts[a]=gross-min(U(11520),gross-duplicates[a]);
            }
            if(h>=0){
                int overlap=PairTail::intersection(h,codes[0],codes[1]);
                for(int a=0;a<4;a++)if(!excluded[a]){
                    assert(c.cuts[a]<=unsigned(overlap));c.cuts[a]=overlap;
                }
            }
            charges[price].push_back(c);
        }
    }
    }
    for(auto &c:charges[price]){
        Row e;for(int i=0;i<12;i++)e[i]=target[c.undo[i]];
        int j=locate(e);
        for(int a=0;a<4;a++)
            saved+=U(c.cuts[a])*before[start-7][j/48][act[j%48].axis[a]];
    }
    return saved;
}
