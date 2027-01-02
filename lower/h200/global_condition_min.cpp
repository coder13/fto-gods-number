// Minimize a linear score over all assignments of each centre palette.
// Scores share a scale only within the same layer.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
using namespace std;
using U=uint64_t;
using I=__int128_t;
struct Cell{I value;U ties;unsigned code;};
string dec(I x){
    string s;
    do{s+=char(48+x%10);x/=10;}while(x);
    reverse(s.begin(),s.end());return s;
}
int main(int argc,char** argv){
    if(argc!=2)return 2;
    ifstream in(argv[1],ios::binary);
    int step[256]={};
    for(int i=1;i<256;i++)for(int k=0;k<4;k++)step[i]+=(i>>(2*k))&3;
    for(int i=0;i<416888;i++){
        U record[97];
        if(!in.read((char*)record,sizeof(record)))return 3;
        I cost=0;U ties=1;unsigned code[2];
        for(int p=0;p<2;p++){
            Cell dp[256];dp[0]={0,1,0};
            for(int state=1;state<256;state++){
                int j=step[state]-1;
                Cell best={I(1)<<120,0,0};
                for(unsigned k=0;k<4;k++)if((state>>(2*k))&3){
                    auto t=dp[state-(1<<(2*k))];
                    t.value+=record[1+p*48+4*j+k];
                    t.code|=k<<(2*j);
                    if(t.value<best.value)best=t;
                    else if(t.value==best.value)best.ties+=t.ties;
                }
                dp[state]=best;
            }
            cost+=dp[255].value;ties*=dp[255].ties;code[p]=dp[255].code;
        }
        cout<<dec(cost)<<" "<<record[0]<<" "<<ties<<" "<<code[0]<<" "<<code[1]<<"\n";
    }
    if(in.peek()!=EOF)return 4;
}
