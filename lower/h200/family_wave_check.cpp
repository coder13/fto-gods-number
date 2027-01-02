// Independent of the join's ranking, frame action, and centre key.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <fstream>
#include <stdexcept>
#include <string>
#include <unordered_set>
using B=uint8_t;
template<size_t N>using Row=std::array<B,N>;
static void require(bool ok){if(!ok)throw std::runtime_error("bad replay");}
template<size_t N>Row<N> applyMove(const Row<N>& x,const Row<N>& p){
    Row<N> y;
    for(size_t i=0;i<N;++i)y[i]=x[p[i]];
    return y;
}
template<size_t N>struct Model{
    Row<N> moves[16],goals[12];
    void validate(){
        for(int k=0;k<16;k++)for(size_t i=0;i<N;i++){
            require(moves[k][i]<N);
            require(moves[k^8][moves[k][i]]==i);
        }
    }
    Row<N> start(int f,const std::string& path)const{
        Row<N> x=goals[f];
        for(auto it=path.rbegin();it!=path.rend();++it)x=applyMove(x,moves[*it^8]);
        Row<N> y=x;
        for(B m:path)y=applyMove(y,moves[m]);
        require(y==goals[f]);
        return x;
    }
};
struct Projection{
    B native[8],corner[24],edge[12][2],label[8][8],centre[24];
    Row<60> project(const Row<72>& x)const{
        Row<60> y;
        for(int i=0;i<24;i++){
            y[i]=native[x[corner[i]]];
            y[36+i]=36+native[x[centre[i]]];
        }
        for(int i=0;i<12;i++)y[24+i]=label[x[edge[i][0]]][x[edge[i][1]]];
        return y;
    }
};
template<class T>void load(std::ifstream& f,T& t){
    require(bool(f.read(reinterpret_cast<char*>(&t),sizeof(t))));
}
static std::string shape(const Row<60>& x,int side){
    // Record position masks in first-appearance order.
    B names[8]{},next=1;
    std::string out;
    for(int i=0;i<24;i++){
        if((i<9 || (15<=i && i<18))!=(side==0))continue;
        B v=x[36+i];require(36<=v && v<44);
        if(!names[v-36])names[v-36]=next++;
        out+=char('0'+names[v-36]-1);
    }
    require(next==5);
    return out;
}
static std::string edge(const Row<60>& x){
    std::string s;
    for(int i=24;i<36;i++){
        require(24<=x[i] && x[i]<36);
        s+="0123456789ab"[x[i]-24];
    }
    return s;
}
#ifndef FAMILY_WAVE_LIBRARY
int main(int argc,char** argv) try{
    require(argc==4 || argc==6);
    std::ofstream out;
    const bool pairs=argc==6 && std::string(argv[5])=="pairs";
    if(argc==6){
        require(pairs || std::string(argv[5])=="forward");
        out.open(argv[4]);require(bool(out));
    }
    std::ifstream f(argv[1],std::ios::binary);
    Model<60> a;
    Model<72> b;
    Projection p;
    B allow[256];
    load(f,a);load(f,b);load(f,p);load(f,allow);require(f.peek()==EOF);
    a.validate();b.validate();
    for(auto& g:b.goals)for(B v:g)require(v<8);
    for(auto i:p.corner)require(i<72);
    for(auto i:p.centre)require(i<72);
    for(auto& pair:p.edge)for(auto i:pair)require(i<72);
    for(int i=0;i<12;i++)require(p.project(b.goals[i])==a.goals[i]);
    int side=std::stoi(argv[2]),depth=std::stoi(argv[3]);
    require((side==0 || side==1) && depth>=0 && depth<=14);
    std::string token,key,raw;
    unsigned long long rows=0,leaves,visits,total;
    double seconds;
    require(bool(std::cin>>token>>total>>seconds) && token=="index");
    std::cout<<"index "<<total<<" "<<seconds<<"\n";
    while(std::cin>>token){
        require(token=="begin" && bool(std::cin>>key) && key.size()==36);
        std::unordered_set<std::string> seen,patterns,bodies,reverse,retained;
        rows=0;
        while(std::cin>>token && token=="hit"){
            int frame;
            require(bool(std::cin>>frame>>raw) && frame>=0 && frame<12);
            std::string path;
            if(raw!="-")for(char c:raw){
                auto m=std::string("0123456789abcdef").find(c);
                require(m<16 && (path.empty() || allow[16*B(path.back())+m]));
                path+=char(m);
            }
            require(int(path.size())<=depth);
            auto x=a.start(frame,path);
            require(x==p.project(b.start(frame,path)));
            require(edge(x)+shape(x,side)==key.substr(0,24));
            std::string inverse;
            for(auto i=path.rbegin();i!=path.rend();++i)inverse+=char(*i^8);
            auto y=a.start(0,inverse);
            require(y==p.project(b.start(0,inverse)));
            reverse.emplace(reinterpret_cast<const char*>(y.data()),60);
            auto v=shape(x,side^1);
            if(v==key.substr(24))std::cout<<"match "<<frame<<" "<<raw<<"\n";
            patterns.emplace(v);
            bool first=seen.emplace(reinterpret_cast<const char*>(x.data()),60).second;
            if(first)retained.emplace(reinterpret_cast<const char*>(y.data()),60);
            if(argc==6 && (pairs || first)){
                const char* digits="0123456789abcdef";
                for(auto z:x)out<<digits[z>>4]<<digits[z&15];
                out<<'\t'<<raw;
                if(pairs){
                    out<<'\t';
                    for(auto z:y)out<<digits[z>>4]<<digits[z&15];
                    out<<'\t';
                    if(inverse.empty())out<<'-';
                    for(B m:inverse)out<<digits[m];
                }
                out<<'\n';
            }
            bodies.emplace(reinterpret_cast<const char*>(x.data()+24),36);
            ++rows;
        }
        require(token=="done" && bool(std::cin>>leaves>>visits>>total>>seconds) && total==rows);
        std::cout<<"done "<<key<<" "<<leaves<<" "<<visits<<" "<<rows<<" "<<seconds<<" "
                 <<patterns.size()<<" "<<bodies.size()<<" "<<seen.size()<<" "
                 <<reverse.size()<<" "<<retained.size()<<std::endl;
    }
    require(std::cin.eof() && bool(std::cout));
    if(argc==6){out.close();require(bool(out));}
    return 0;
}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
#endif
