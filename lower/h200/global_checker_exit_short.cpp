// Use the supplied Jan 1 edge catalogue. F counts normalized paths
// in one fixed physical edge frame from any of the solved frames.
#define EXTRA_TESTS
#include "capacity.cpp"
#include "global_checker_exit_all.hpp"
int main(int argc,char** argv){
    read_input();
    vector<array<int,32>> next(N);
    for(int i=0;i<N;i++)for(int a=0;a<4;a++)for(int m=0;m<8;m++)
        next[i][8*a+m]=locate(mul(rep[i],layer[a][m]))/48;
    // D=1+t-2t^2. Each axis block series I+t A_i+t^2 C_i
    // is (I+t X)(I+t Y), X,Y the two signed turn sums.
    // Its inverse is ((1+t)^2 I-t(1+t) A_i+t^2 C_i)/D^2.
    // The four inverses sum to F^{-1}+3I by first-block partition.
    vector<vector<int64_t>> f(5,vector<int64_t>(N));
    vector<array<U,4>> counts(N);
    assert(mass[0]==1);
    f[0][0]=1;counts[0][0]=1;
    int numer[]={1,2,-3,-4,4};
    U prev=0,last=1;
    for(int d=1;d<=12;d++){
        auto &x=f[(d+4)%5],&y=f[(d+3)%5],&z=f[(d+2)%5],&w=f[(d+1)%5];
        U total=0;
        for(int i=0;i<N;i++){
            int64_t n=-2*x[i]-13*y[i]-12*z[i]+12*w[i];
            if(!i&&d<=4)n+=numer[d];
            for(int a=0;a<4;a++)for(int k=0;k<4;k++){
                int j=next[i][8*a+k];
                n+=x[j]+y[j]-y[next[i][8*a+k+4]];
            }
            assert(n>=0);
            f[d%5][i]=n;
            counts[i][max(0,d-9)]+=n;
            total+=mass[i]*n;
        }
        assert(total==(d==1?16:d==2?208:12*(last+prev)));
        prev=last;last=total;
    }
    // Independent check by first-axis restriction and transported axes.
    vector<array<U,4>> one(N),two(N),cur(N),control(N);
    vector<array<array<U,3>,2>> shortPrefix(argc>1?N:0);
    if(argc>1)for(int s=0;s<2;s++)shortPrefix[0][s][0]=1;
    one[0].fill(1);control[0][0]=1;
    for(int i=0;i<N;i++)for(int a=0;a<4;a++)for(int m=0;m<8;m++){
        int j=locate(mul(rep[i],layer[a][m]));
        next[i][8*a+m]=4*(j/48)+act[j%48].axis[a];
    }
    for(int d=1;d<=12;d++){
        for(int i=0;i<N;i++){
            U v[4]={},sum=0;
            for(int a=0;a<4;a++){
                for(int m=0;m<8;m++){
                    int j=next[i][8*a+m];
                    v[a]+=(m<4?one:two)[j/4][j%4];
                    if(argc>1&&m<4)shortPrefix[i][1-m/2][max(0,d-10)]+=one[j/4][j%4];
                }
                sum+=v[a];
            }
            for(int a=0;a<4;a++)cur[i][a]=sum-v[a];
            control[i][max(0,d-9)]+=sum;
        }
        two.swap(one);one.swap(cur);
    }
    assert(control==counts);
    if(argc==3 && string(argv[1])=="all"){support(argv[2],shortPrefix,one,next);return 0;}
    if(argc>1){
        // one[e][a] counts depth 12 paths avoiding axis a on the
        // target end. For the unrestricted thirteen-turn prefix
        // undo the last singleton on the side opposite the B run.
        for(int z=1;z<argc;z++){
            int dst=stoi(argv[z]);U top=0,lower=0;
            vector<array<U,3>> totals(N);
            for(int side=0;side<2;side++)for(int ax=0;ax<4;ax++)
            for(int m=0;m<2;m++)for(int ay=0;ay<4;ay++)if(ay!=ax)
            for(int n=0;n<4;n++)for(int t=0;t<81;t++){
                Row e=mul(mul(mul(rep[dst],layer[ay][n]),layer[ax][2*(1-side)+m]),tail[side][t].back);
                int ixEdge=locate(e),edge=ixEdge/48;
                auto &pre=shortPrefix[edge][side^act[ixEdge%48].flip];
                for(int k=0;k<3;k++)lower+=pre[k]*tail[side][t].ball[k];
                totals[edge][2]+=tail[side][t].ball[3]*(48/mass[edge]);
                for(int a=0;a<4;a++)for(int b=0;b<2;b++){
                    Row src=mul(e,layer[a][2*(1-side)+b]);
                    int ix=locate(src),id=ix/48;
                    U value=one[id][act[ix%48].axis[a]]*tail[side][t].ball[3];
                    top+=value;
                    totals[id][0]+=value;
                    totals[edge][1]+=value;
                }
            }
            cout.write((char*)&lower,sizeof lower);
            cerr<<"top "<<dst<<" "<<top<<"\n";
            for(auto &row:totals)cout.write((char*)&row,sizeof row);
        }
        return 0;
    }
    for(auto &row:counts)cout.write((char*)&row,sizeof row);
}
