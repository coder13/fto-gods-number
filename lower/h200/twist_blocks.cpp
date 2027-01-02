// Positive-only search for a repeating word up to a symmetry of the puzzle.
// The goal has all six corners twisted. Test all twelve possible frames.
#include <array>
#include <iostream>
#include <vector>
#include <string>
#include <algorithm>
#include <stdexcept>
using namespace std;
using Row=array<unsigned char,60>;
struct Action {Row p,inv;array<int,16> rename;int order;};
vector<Action> actions;
Row start,perm[16],goal[60];
bool ok[16][16];
int path[12];
const string digits="0123456789abcdef";
Row readrow(){
    Row x;
    for(auto& a:x){int b;if(!(cin>>b)||b<0||b>=60) throw runtime_error("bad row");a=b;}
    return x;
}
void visit(const Row& x,int depth,int limit){
    if(depth>=4){
        for(auto& a:actions){
            int times=a.order;
            if(depth*times>23)continue;
            auto piece=[&](int i){
                for(int k=0;k<times;k++) i=x[a.p[i]];
                return start[i];
            };
            auto& f=goal[piece(24)];
            bool found=true;
            for(int i=25;i<60;i++) if(piece(i)!=f[i]){found=false;break;}
            if(!found)continue;
            for(int i=0;i<24;i++) if(piece(i)!=f[i]){found=false;break;}
            if(found){
                // (x p)^n = x (p x p^-1) ... when p^n=1
                for(int r=0;r<times;r++)for(int j=0;j<depth;j++){
                    int m=path[j];
                    for(int z=0;z<r;z++) m=a.rename[m];
                    cout<<digits[m];
                }
                cout<<endl;
                exit(0);
            }
        }
    }
    if(depth==limit)return;
    for(int m=0;m<16;m++)if(ok[path[depth-1]][m]){
        Row next;
        for(int i=0;i<60;i++) next[i]=x[perm[m][i]];
        path[depth]=m;
        visit(next,depth+1,limit);
    }
}
int main(){
    start=readrow();
    for(auto& m:perm)m=readrow();
    for(int i=0;i<12;i++){auto f=readrow();goal[f[24]]=f;}
    int n;cin>>n;
    for(int j=0;j<n;j++){
        Action a{};
        a.p=readrow();
        cin>>a.order;
        for(auto& m:a.rename) cin>>m;
        actions.push_back(a);
    }
    for(auto& row:ok)for(auto& v:row)cin>>v;
    int limit;cin>>limit;
    if(!cin||limit<1||limit>11)return 1;
    path[0]=0;
    visit(perm[0],1,limit);
}
