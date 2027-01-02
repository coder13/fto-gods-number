"""Raw constructive volume ceilings for fixed trit rectangle schemes."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
from model import solved,moves,rotations,step,allow,require
source=r"""
#define main oldmain
#include "six_axis_volume.cpp"
#undef main
int main(){
 setup();
 for(int g=0;g<2;g++){
 vector<int> q{0},d(933120,-1);d[0]=0;
 for(int i=0;i<q.size();i++){
 int v=q[i],c=v/81,a=v%81;
 for(int j=0;j<8;j++){
 int f=array<int,4>{1,3,9,27}[j%4],dig=(a/f)%3;
 int w=81*H[g].arcs[c][j]+a+((dig+1+j/4)%3-dig)*f;
 if(d[w]<0){q.push_back(w);d[w]=d[v]+1;}
 }}
 for(int t:{1,3,9,27,81}){
 int counts[12]={};
 for(int c=0;c<11520;c++)for(int a=0;a<t;a++){
 int mx=0;
 for(int j=a;j<81;j+=t)mx=max(mx,d[81*c+j]);
 counts[mx]+=81/t;
 }
 for(auto k:counts)cout<<k<<" ";cout<<endl;
 }
 }
}
"""
def middles(tight):
    A={0,1,2,5}
    yield 1
    v=[int(not tight or i%8 not in A) for i in range(16)]
    yield 0 if tight else sum(v)
    for n in range(2,24):
        free=[sum(v[i] for i in range(16) if step(moves[i],moves[j])!=step(moves[j],moves[i])) for j in range(16)]
        v=free if tight and n==2 else [sum(v[i] for i in range(16) if allow[i*16+j]) for j in range(16)]
        yield sum(free[j] for j in range(16) if j%8 in A) if tight else sum(v)

def main():
    with TemporaryDirectory() as tmp:
        exe=Path(tmp)/'trit'
        subprocess.run(['c++','-std=c++17','-O3','-I',Path(__file__).resolve().parent,'-x','c++','-','-o',exe],input=source.encode(),check=True)
        out=subprocess.check_output([exe],input=solved+b''.join(moves+rotations)).decode().splitlines()
    H=[list(map(int,s.split())) for s in out[2:]]
    require(H[:5]==H[5:] and all(sum(h)==933120 for h in H),'histogram')
    N=31408133379194880000000
    for i in range(5):print('fixed',i,H[i])
    for tight,a,b in [(False,0,0),(False,3,3),(False,0,4),(True,4,4)]:
        mass=0
        for l,n in enumerate(middles(tight)):
            mass+=n*sum(u*v for i,u in enumerate(H[a]) for j,v in enumerate(H[b]) if i+j+l<=23)
            if (tight and 10<=l<=13) or (not tight and l==23):
                print('tight',tight,'fixed',a,b,'middle cap',l,'raw',mass,'fraction',mass/N)

if __name__=='__main__':main()
