// Replay only supplied routes, without the colour index or proposal generator.
// For each of the 2489 misses find a valid continuation from a shorter entry
// and compare the resulting labelled site actions in both puzzle models.
#define FAMILY_OFFSETS_LIBRARY
#include "family_wave_offsets.cpp"
#include <sstream>
namespace checkfold {
using namespace wheel;
using Physical=Row<72>;
vector<Site> tail60(H);
vector<Physical> tail72(H);
template<size_t N>Row<N> follow(Row<N> x,const string& path,const Model<N>& model){
    for(B m:path)x=applyMove(x,model.moves[m]);
    return x;
}
string parse(const string& s){
    string out;
    if(s!="-")for(char c:s){
        U m=string("0123456789abcdef").find(c);require(m<16);out.push_back(m);
    }
    return out;
}
void tables(){
    tail60[0]=id;iota(tail72[0].begin(),tail72[0].end(),0);
    for(U n=1;n<=11;n++)for(U h=1;h<H;h++)if(cost[h]==n){
        U p=parent[h],m=faces[via[h]%4]+8*(via[h]/4);
        require(cost[p]+1==n);
        tail60[h]=applyMove(tail60[p],a.moves[m]);
        tail72[h]=applyMove(tail72[p],b.moves[m]);
        require(tail60[h]==applyMove(core[h/T],offset[h%T]));
    }
    for(U h=0;h<H;h++)for(U k=0;k<8;k++){
        U m=faces[k%4]+8*(k/4),v=arc[h/T][k]*T+nextT[h%T][k];
        require(applyMove(tail60[h],a.moves[m])==tail60[v]);
        require(applyMove(tail72[h],b.moves[m])==tail72[v]);
    }
    cout<<"transitions "<<8*H<<" elapsed "<<now()<<endl;
}
struct Short{U len,c,t;Site native;Physical physical;};
void universals(const string& path){
    ifstream f(path);string p,q,h;U count=0,cheap=0;
    while(f>>p){
        require(bool(f>>q>>h));
        auto original=parse(p),shorter=parse(q),shift=parse(h);
        U k=14-original.size()+shorter.size();require(k<=13);
        U c=0,t=0;
        for(B m:shift){
            U i=find(faces.begin(),faces.end(),m%8)-faces.begin();require(i<4);
            i+=4*(m>=8);c=arc[c][i];t=nextT[t][i];
        }
        auto u=follow(id,original,a),v=follow(id,shorter,a);
        auto x=follow(tail72[0],original,b),y=follow(tail72[0],shorter,b);
        require(u==applyMove(v,tail60[c*T+t])&&x==applyMove(y,tail72[c*T+t]));
        for(U z:miss){
            U tr=0;for(U l:unit)tr+=l*((t/l+z%T/l)%3);
            U ix=fast(c,z/T)*T+tr;
            require(k+cost[ix]<=23);
            require(applyMove(u,tail60[z])==applyMove(v,tail60[ix]));
            require(applyMove(x,tail72[z])==applyMove(y,tail72[ix]));
        }
        count++;cheap+=k<=12;
    }
    require(f.eof()&&count==1683);
    cout<<"universal "<<count<<" through12 "<<cheap<<" checks "<<count*miss.size()<<" elapsed "<<now()<<endl;
}
void audit(const string& file){
    ifstream f(file);require(bool(f));string line;
    set<L> keys;U paths=0,multiple=0;L checked=0;Site edges{};
    while(getline(f,line)){
        istringstream row(line);L token;
        require(bool(row>>token)&&token>>60==13);
        U g=frame(token,13);
        auto p=pathTo(token)+char(0);
        auto s=follow(a.goals[g],p,a);auto x=follow(b.goals[g],p,b);
        require(s==projection.project(x));
        if(keys.empty())edges=s;
        require(equal(s.begin()+24,s.begin()+36,edges.begin()+24));
        require(keys.insert(entry(s,14)>>16).second);
        vector<Short> options;
        string q,h;
        while(row>>q){
            require(bool(row>>h));
            auto v=parse(q),w=parse(h);
            require(v.size()<=13&&w.size()<=11);
            auto t=follow(a.goals[g],v,a);auto y=follow(b.goals[g],v,b);
            require(t==projection.project(y));
            U c=0,z=0;
            for(B m:w){
                U k=find(faces.begin(),faces.end(),m%8)-faces.begin();
                require(k<4);k+=4*(m>=8);
                c=arc[c][k];z=nextT[z][k];
            }
            require(applyMove(t,tail60[c*T+z])==s&&applyMove(y,tail72[c*T+z])==x);
            options.push_back({U(v.size()),c,z,t,y});paths++;
        }
        require(!options.empty());multiple+=options.size()>1;
        for(U r:miss){
            bool hit=false;
            for(auto& opt:options){
                U tr=0;
                for(U k:unit)tr+=k*((opt.t/k+r%T/k)%3);
                U y=fast(opt.c,r/T)*T+tr;
                if(cost[y]+opt.len>23)continue;
                require(applyMove(s,tail60[r])==applyMove(opt.native,tail60[y]));
                require(applyMove(x,tail72[r])==applyMove(opt.physical,tail72[y]));
                checked++;hit=true;break;
            }
            require(hit);
        }
    }
    require(f.eof());
    cout<<"blocks "<<keys.size()<<" alternatives "<<paths<<" multiple "<<multiple<<" gaps "<<checked
        <<" elapsed "<<now()<<endl;
}
}
int main(int argc,char** argv)try{
    using namespace checkfold;
    require(argc==6);setup(argv[1],argv[2]);init();prepare();initTr();tables();universals(argv[5]);
    audit(argv[3]);audit(argv[4]);
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
