// Direct control. Replay the extended scrambles afresh for each face.
// Count common misses in the post-extension coordinates, testing a moved
// B turn by prefixing it to the proposed remaining subgroup action.
#define FAMILY_FOLD_LIBRARY
#include "family_wave_fold.cpp"
namespace foldcheck {
using namespace fold;
struct Item{L raw;U code;};
struct Alternative{U c,e;};
struct Ref {
    vector<Alternative> v;
    U count(Item* begin,Item* end,int stage,U lane,fold::Stats& st){
        st.blocks++;v.clear();
        U n=0;
        for(auto p=begin;p!=end;){
            U c=(p->raw>>2)&16383;
            U flags=0;
            while(p!=end&&((p->raw>>2)&16383)==c){
                U code=p->code;
                U cost=stage==0?(p->raw&3)+12:stage==1?code%16:(code/16)%16;
                U rotation=stage==2?code/256:0;
                flags|=1u<<(cost<=12?0:cost==14?1:2+rotation);
                ++p;
            }
            n++;
            if(flags&1)v.push_back({c,4});
            else if(flags==2)v.push_back({c,3});
            else for(U r=0;r<3;r++)if(flags&(4<<r))v.push_back({c,r});
        }
        st.entries+=n;
        U best=0,num10=0;
        for(U j=0;j<v.size();j++){
            if(v[j].e==4){st.direct++;return 0;}
            if(v[j].e!=3){best=j;num10++;}
        }
        st.pairs+=n==2;
        bool mixed=n==2&&v.size()==2&&num10==1;
        st.mixed+=mixed;
        swap(v[0],v[best]);
        if(v.size()==1)return num10?32:2489;
        U gaps=0;
        if(!num10&&v.size()==2){
            gaps=joint[fast(invCore[v[1].c],v[0].c)];
        }else{
            U b=laneB[lane];
            for(U h:num10?far:miss){
                U x=h/T,t=h%T;
                if(v[0].e==1||v[0].e==2){
                    U r=b+(v[0].e==1?4:0);
                    x=fast(arc[0][r],x);t=nextT[t][r];
                }
                U abs=fast(v[0].c,x);
                bool covered=false;
                for(U j=1;j<v.size();j++){
                    U y=fast(invCore[v[j].c],abs),s=t;
                    if(v[j].e==1||v[j].e==2){
                        U r=b+(v[j].e==2?4:0);
                        y=fast(arc[0][r],y);s=nextT[s][r];
                    }
                    if(cost[y*T+s]<=(v[j].e==3?9:10)){covered=true;break;}
                }
                gaps+=!covered;
            }
        }
        st.extra+=!gaps;st.okMixed+=!gaps&&mixed;
        return gaps;
    }
    static U joint[C];
};
U Ref::joint[C];
void control(const string& path,U lane){
    U m=movesA[lane],g=opp[lane%4];
    double t=now();Site edge;auto data=read(path,2,m,edge,true);
    double replay=now();ifstream f(path,ios::binary);
    vector<Item> list(data.size());
    for(U j=0;j<data.size();j++){
        L token;load(f,token);int n=token>>60;
        // Sum powers of commuting faces by cancellation in C3.
        int x=m>=8?-1:1,y=0;
        for(int k=0;k<2&&n;k++){
            U z=token&15;
            if(z%8==g)y+=z<8?1:-1;
            else if(z%8==m%8)x+=z<8?1:-1;
            else break;
            token>>=4;n--;
        }
        U b=(3+y)%3,l=n+(x%3!=0);
        list[j]={order(data[j]),(b<<8)+(l<<4)+l+(b!=0)};
    }
    sort(list.begin(),list.end(),[](auto x,auto y){return x.raw<y.raw;});
    Ref ref;fold::Stats stats[3];
    for(auto p=list.data();p!=list.data()+list.size();){
        auto end=p+1;
        while(end!=list.data()+list.size()&&(end->raw>>16)==(p->raw>>16))end++;
        for(U k=0;k<3;k++){
            U n=ref.count(p,end,k,lane,stats[k]);
            stats[k].hash^=mix(((p->raw>>16)<<16)|n);
            stats[k].gaps+=n;
        }
        p=end;
    }
    for(U k=0;k<3;k++)stats[k].print(lane,k);
    cout<<"replay "<<replay-t<<" elapsed "<<now()-t<<endl;
}
}
int main(int argc,char** argv)try{
    using namespace foldcheck;
    require(argc==6);
    setup(argv[1],argv[2]);init();prepare();
    for(U i=0;i<8;i++)laneB[i]=find(faces.begin(),faces.end(),opp[i%4])-faces.begin();
    for(U d=0;d<C;d++)for(U h:miss)Ref::joint[d]+=cost[fast(d,h/T)*T+h%T]>9;
    cout<<"setup "<<now()<<endl;
    U lanes=stoul(argv[5]);require(lanes>0&&lanes<=8);
    for(int i=3;i<5;i++)for(U j=0;j<lanes;j++)control(argv[i],j);
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
