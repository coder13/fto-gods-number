// Two editable segments in S = P A M B T. Replace A and B by shorter
// words X and Y using TWIST P X M = goal T^-1 Y^-1, including M empty.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using Row=array<uint8_t,60>;
const string digits="0123456789abcdef";
Row perm[16],start,goal,middle,unit;
int ok[256],head[1<<20];
struct Entry{Row state;int next;string word;};
vector<Entry> bank;
string prefix,mid,suffix;
Row apply_word(Row x,const string& w){
    for(char c:w){
        auto p=perm[digits.find(c)];
        Row y;
        for(int i=0;i<60;i++)y[i]=x[p[i]];
        x=y;
    }
    return x;
}
string undo(string s){
    reverse(s.begin(),s.end());
    for(auto& c:s)c=digits[digits.find(c)^8];
    return s;
}
unsigned hash_row(const Row& x,const Row& p){
    unsigned h=0;
    for(int i=24;i<36;i++)h=31*h+x[p[i]];
    for(int i=36;i<60;i+=3)h=31*h+x[p[i]];
    return (h*2654435761U)>>12;
}
template<bool build>void walk(Row x,int prev,int d,string& s){
    if(build){
        auto h=hash_row(x,unit);
        bank.push_back({x,head[h],s});
        head[h]=int(bank.size())-1;
    }else{
        auto h=hash_row(x,middle);
        for(int j=head[h];j!=-1;j=bank[j].next){
            int k=0;
            while(k<60&&x[middle[k]]==bank[j].state[k])k++;
            if(k==60){
                cout<<prefix+s+mid+undo(bank[j].word)+suffix<<endl;
                exit(0);
            }
        }
    }
    if(!d)return;
    for(int m=0;m<16;m++)if(prev<0||ok[16*prev+m]){
        Row y;
        for(int i=0;i<60;i++)y[i]=x[perm[m][i]];
        s+=digits[m];walk<build>(y,m,d-1,s);s.pop_back();
    }
}
int main(){
    auto read=[](Row& row){for(auto& x:row){int k;if(!(cin>>k)||k<0||k>=60)abort();x=k;}};
    for(int i=0;i<60;i++)unit[i]=i;
    for(auto& p:perm)read(p);
    read(start);read(goal);
    for(auto& x:ok)cin>>x;
    string w,s;
    cin>>w;
    bank.reserve(490000);
    if(w.size()!=24||apply_word(start,w)!=goal)abort();
    for(int gaps:{9,12}){
        int right=(gaps-1)/2,left=gaps-1-right;
        for(int t=0;t<=24-gaps;t++){
            suffix=w.substr(24-t);
            fill(begin(head),end(head),-1);bank.clear();
            walk<true>(apply_word(goal,undo(suffix)),-1,right,s);
            for(int a=0;a<=24-gaps-t;a++){
                prefix=w.substr(0,a);
                int width=24-t-gaps-a;
                if(width&&gaps==12)continue;
                for(int j=1;j<gaps;j++){
                    mid=w.substr(a+j,width);
                    middle=apply_word(unit,mid);
                    walk<false>(apply_word(start,prefix),-1,left,s);
                    if(!width)break;
                }
            }
        }
        cerr<<"checked "<<gaps<<"-turn edits\n";
    }
}
