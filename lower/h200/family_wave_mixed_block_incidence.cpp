// Exact cross-checkerboard incidence x b = x a r.
// Corner and edge coordinates determine the only possible b for (a,r).
#define FAMILY_WAVE_LIBRARY
#include "family_wave_ball.cpp"
#include <fstream>
using EdgeMap=map<E,int>;
int main(int argc,char**argv)try{
    ck(argc==3,"states output");setup();
    ifstream in(argv[1],ios::binary);
    vector<P> states;P x;
    while(in.read((char*)x.data(),60))states.push_back(x);
    ck(in.eof()&&in.gcount()==0&&!states.empty(),"states");
    for(auto s:states){
        E e=edge(s);set<B> unique(e.begin(),e.end());ck(unique.size()==12,"distinct edges");
        set<C> orbit;
        for(auto& p:H[0].core)orbit.insert(corner(prod(s,p)));
        ck(orbit.size()==11520,"free corner action");
    }
    EdgeMap edges;
    for(int i=0;i<81;i++)ck(edges.emplace(edge(H[1].trits[i]),i).second,"edge rank");
    vector<P> right(933120);
    for(int c=0;c<11520;c++)for(int t=0;t<81;t++)right[c*81+t]=prod(H[1].core[c],H[1].trits[t]);
    vector<L> matches(states.size());vector<int> seen(933120,-1),perA(933120);
    map<pair<array<int,4>,array<int,4>>,L> hist;
    L projected=0,raw=0,checks=0;
    auto start=Clock::now();
    for(int c=0;c<11520;c++)for(int t=0;t<81;t++){
        int ai=c*81+t;P a=prod(H[0].core[c],H[0].trits[t]);
        for(int r=0;r<12;r++){
            P ar=prod(a,rot[r]);
            auto ci=H[1].index.find(corner(ar));if(ci==H[1].index.end())continue;
            auto ei=edges.find(edge(ar));if(ei==edges.end())continue;
            int bi=ci->second*81+ei->second;const P& b=right[bi];
            ck(corner(b)==corner(ar)&&edge(b)==edge(ar),"projection");
            ck(seen[bi]<0,"duplicate projected b");seen[bi]=ai;perA[ai]++;
            projected++;
            P h=prod(ar,inv(b));
            for(int j=0;j<36;j++)ck(h[j]==j,"relative support");
            bool visited[60]{};array<array<int,4>,2> cycles{};
            for(int orbit=0;orbit<2;orbit++)for(int q:(orbit?Bset:A))if(!visited[q]){
                int n=0,k=q;do{ck(k>=36&&k<60&&!visited[k],"cycle");visited[k]=true;n++;k=h[k];}while(k!=q);
                cycles[orbit][n<=3?n-1:3]++;
            }
            hist[{cycles[0],cycles[1]}]++;
            bool possible=cycles[0][3]==0&&cycles[1][3]==0;
            for(int z=0;z<int(states.size());z++){
                auto& s=states[z];bool ok=possible;
                if(ok)for(int j=36;j<60;j++)if(s[b[j]]!=s[ar[j]]){ok=false;break;}
                if(ok)matches[z]++;
                if(projected%997==0&&z<3){
                    ck(ok==(prod(s,b)==prod(prod(s,a),rot[r])),"full equality control");checks++;
                }
            }
        }
    }
    ofstream out(argv[2]);ck(bool(out),"output");
    out<<"projected "<<projected<<" controls "<<checks<<"\n";
    for(auto [k,n]:hist){
        out<<"cycles";for(auto a:{k.first,k.second})for(int x:a)out<<" "<<x;
        out<<" "<<n<<"\n";
    }
    for(int z=0;z<int(states.size());z++)out<<"state "<<z<<" "<<matches[z]<<"\n";
    out<<"elapsed_ms "<<millis(start)<<"\n";ck(bool(out),"write");
    cout<<"projected "<<projected<<" states "<<states.size()<<" cycle_types "<<hist.size()
        <<" full_controls "<<checks<<" ms "<<millis(start)<<endl;
}catch(exception& e){cerr<<e.what()<<endl;return 1;}
