// Reconstruct each selected block without the compiled colour index.
// Audit every B path once, then try its missing positions individually.
#define FAMILY_PALETTE81_LIBRARY
#include "family_wave_palette81.cpp"
namespace verify81 {
using namespace cover81;
string suffix(U h){return original(h).substr(1);}
void checkGroup(){
    for(U h=0;h<H;h++){
        Site p=id;
        string w=suffix(h);require(w.size()==cost[h]);
        for(B m:w)p=applyMove(p,a.moves[m]);
        require(p==applyMove(core[h/T],offset[h%T]));
        for(U m=0;m<8;m++)require(cost[T*arc[h/T][m]+nextT[h%T][m]]<=cost[h]+1);
    }
    cout<<"suffixes "<<H<<" elapsed "<<now()<<endl;
}
struct Entry{Site base,post;string path;U c,frame;};
void checkTarget(Site state,string w,U goal){
    require(w.size()<=23);
    reverse(w.begin(),w.end());for(char& m:w)m^=8;
    require(native.start(a,goal,w)==state);
    require(projection.project(stickers.start(b,goal,w))==state);
}
void audit(const string& input,const string& output){
    ifstream f(input);ofstream out(output);require(bool(f)&&bool(out));
    L key,token;map<L,vector<Entry>> groups;
    Site edge{};U anchors=0;
    while(f>>key){
        require(bool(f>>token)&&token>>60<=13);
        auto& v=groups[key];U g=frame(token,token>>60);auto w=pathTo(token);
        auto p=a.goals[g];
        for(B m:w)p=applyMove(p,a.moves[m]);
        auto post=applyMove(p,a.moves[0]);
        checkTarget(post,w+char(0),g);
        if(!anchors)edge=post;
        require(equal(edge.begin()+24,edge.begin()+36,post.begin()+24));
        require(order(entry(post,w.size()+1))>>16==key);
        v.push_back({p,post,w,findCore(post),g});anchors++;
    }
    require(f.eof()&&anchors);
    L exceptions=0,fixed=0,zero=0,from12=0,from13=0;
    for(auto& [k,v]:groups){
        auto& root=*min_element(v.begin(),v.end(),[](auto& p,auto& q){return p.path.size()<q.path.size();});
        require(root.path.size()>=12);
        auto z=applyMove(root.post,back[root.c]);
        for(auto& p:v)require(applyMove(p.post,back[p.c])==z);
        U holesHere=0;
        for(U h:miss){
            if(root.path.size()+1+cost[h]<=23)continue;
            exceptions++;
            Site target=applyMove(applyMove(root.post,core[h/T]),offset[h%T]);
            U y=findCore(target);
            bool found=false;
            for(auto& p:v){
                U e=T*compose(invCore[p.c],y)+h%T;
                if(p.path.size()+1+cost[e]>23)continue;
                checkTarget(target,p.path+char(0)+suffix(e),p.frame);
                found=true;break;
            }
            if(found)continue;
            holesHere++;
            for(auto& p:v){
                U e=T*compose(invCore[p.c],y)+h%T;
                require(cost[e]>22-p.path.size());
                for(auto j:options[13-p.path.size()][at[e]]){
                    auto& r=all[j];require(r.h==e);
                    auto s=p.base;for(B m:r.path)s=applyMove(s,a.moves[m]);
                    if(s!=target)continue;
                    string w=p.path+r.path;checkTarget(target,w,p.frame);
                    reverse(w.begin(),w.end());for(char& m:w)m^=8;
                    string hex="0123456789abcdef";
                    for(B a:target)out<<hex[a>>4]<<hex[a&15];
                    out<<" "<<hexPath(w)<<"\n";
                    found=true;fixed++;zero+=h%T==0;from12+=p.path.size()==12;from13+=p.path.size()==13;
                    break;
                }
                if(found)break;
            }
            require(found);
        }
        require(holesHere);
    }
    out.close();require(bool(out));
    cout<<"blocks "<<groups.size()<<" anchors "<<anchors<<" positions "<<groups.size()*H
        <<" outside "<<exceptions<<" shortcuts "<<fixed<<" zero "<<zero
        <<" from12 "<<from12<<" from13 "<<from13<<" elapsed "<<now()<<endl;
}
}
int main(int argc,char** argv)try{
    using namespace verify81;
    require(argc==7);setup(argv[1],argv[2]);init();initTr();readRules(argv[3]);checkGroup();
    for(int j=0;j<2;j++)audit(argv[5+j],string(argv[4])+to_string(j));
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
