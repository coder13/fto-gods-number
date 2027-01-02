// For arrivals q,r compare q*x and r*y using y=(r^-1 q)*x.
namespace PairTail {
using Index=unsigned short;
using Perm=array<Index,11520>;
array<array<Index,8>,11520> go;
array<array<unsigned char,11520>,81> dist;
vector<string> key(11520);
unordered_map<string,Index> ids;
vector<Index> order;
Perm parent,letter;
map<int,Perm> shift;
unordered_map<U,int> counts;
bool enabled=false;
void init(const unordered_map<string,Index>& table){
    ids=table;
    for(auto &p:ids)key[p.second]=p.first;
    array<array<int,8>,81> next;
    Row e;iota(e.begin(),e.end(),0);
    string id(24,' ');iota(id.begin(),id.end(),0);
    int start=-1;
    for(int t=0;t<81;t++){
        Row r=tail[bside][t].back;
        if(r==e)start=t;
        for(int m=0;m<8;m++){
            auto &p=block[m/2][2*bside+m%2];
            Row x;for(int i=0;i<12;i++)x[p[24+i]-24]=r[i];
            int u=0;while(u<81&&tail[bside][u].back!=x)u++;
            assert(u<81);next[t][m]=u;
        }
    }
    assert(start>=0);
    for(int c=0;c<11520;c++)for(int m=0;m<8;m++){
        auto &p=block[m/2][2*bside+m%2];string x(24,' ');
        for(int j=0;j<24;j++)x[j]=key[c][p[j]];
        go[c][m]=ids.at(x);
    }
    int root=ids.at(id);
    order.push_back(root);parent.fill(65535);parent[root]=root;
    for(size_t i=0;i<order.size();i++)for(int m=0;m<8;m++){
        int u=go[order[i]][m];
        if(parent[u]==65535){parent[u]=order[i];letter[u]=m;order.push_back(u);}
    }
    assert(order.size()==11520);
    for(auto &d:dist)d.fill(255);
    vector<int> bfs={11520*start+root};dist[start][root]=0;
    for(size_t i=0;i<bfs.size();i++){
        int t=bfs[i]/11520,c=bfs[i]%11520;
        for(int m=0;m<8;m++){
            int u=next[t][m],v=go[c][m];
            if(dist[u][v]==255){dist[u][v]=dist[t][c]+1;bfs.push_back(u*11520+v);}
        }
    }
    assert(bfs.size()==933120);
    for(int t=0;t<81;t++)for(int k=0;k<4;k++)
        assert(count_if(dist[t].begin(),dist[t].end(),[k](int x){return x<=11-k;})==tail[bside][t].ball[k]);
}
int relative(int a,int b){
    string x(24,' '),inv(24,' ');
    for(int i=0;i<24;i++)inv[key[b][i]]=i;
    for(int i=0;i<24;i++)x[i]=inv[key[a][i]];
    int h=ids.at(x);
    if(!shift.count(h)){
        auto &p=shift[h];p[order[0]]=h;
        for(int c:order)if(c!=order[0])p[c]=go[p[parent[c]]][letter[c]];
        for(int c=0;c<11520;c+=97)for(int j=0;j<24;j++)
            assert(key[b][key[p[c]][j]]==key[a][key[c][j]]);
    }
    return h;
}
int intersection(int h,int a,int b){
    U id=(h*324+a)*324+b;
    auto it=counts.find(id);if(it!=counts.end())return it->second;
    int n=0;auto &p=shift.at(h);
    auto &x=dist[a/4],&y=dist[b/4];
    for(int c=0;c<11520;c++)n+=(x[c]<=11-a%4)&(y[p[c]]<=11-b%4);
    return counts[id]=n;
}
}
