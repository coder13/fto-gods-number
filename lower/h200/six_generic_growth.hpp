// Provisional counts only. No additional path or bitset is committed.
S undoPose[G][C];
B homeSlot[8][8],rankPalette[256],groupOf[2][8];
void prepare(){
    for(U g=0;g<G;g++)for(U k=0;k<C;k++)undoPose[g][symCorner[g][k]]=k;
    fill_n(&rankPalette[0],256,255);
    array<B,4> p={0,1,2,3};U n=0;
    do{
        rankPalette[p[0]+4*p[1]+16*p[2]+64*p[3]]=n++;
    }while(next_permutation(p.begin(),p.end()));
    for(U i=0;i<24;i++)homeSlot[solved[i]][solved[(i/4)*4+(i+1)%4]]=i;
    for(U t=0;t<2;t++){
        fill_n(groupOf[t],8,255);B counts[2]={};
        for(U i=36;i<60;i++){
            B& a=groupOf[t][base[t][i]-36];
            if(a==255)a=4*part(i)+counts[part(i)]++;
        }
        check(counts[0]==4&&counts[1]==4,"group order");
    }
}
struct Provisional{
    vector<L> mask=vector<L>(576*C/64);
    L scanned=0,matchesSeen=0,total=0;
    void accept(U t,Inc j,const Lift& x,const Path& path,const Lift& y,const LongPath& back,L raw,L z){
        U u=x.row>>48,w=y.row>>48;
        for(auto l:path)u=symCorner[l.g][moveCorner[l.m][u]];
        for(auto l:back)w=symCorner[l.g][moveCorner[l.m][w]];
        auto& a=corners[u];auto& b=corners[undoPose[j.g][w]];
        Corner pose;
        for(U i=0;i<24;i++)pose[homeSlot[a[i]][a[(i/4)*4+(i+1)%4]]]=b[i];
        U g=orient[j.v];
        U k=undoPose[g][cornerId.at(cornerCode(pose))];
        U names=0;
        for(U i=0;i<24;i++){
            int pal=part(59-i);
            U l=ic[g][ic[j.g][alph[pal][(raw>>(2*i))&3]]]-36;
            U r=ic[g][ic[j.g][alph[pal][(z>>(2*i))&3]]]-36;
            names|=digit[r]<<(2*groupOf[t][l]);
        }
        U lo=rankPalette[names&255],hi=rankPalette[names>>8];
        check(lo<24&&hi<24,"invalid palette rank");
        U slot=(lo*24+hi)*C+k;
        L& hit=mask[slot>>6];L bit=L(1)<<(slot&63);
        total+=!(hit&bit);hit|=bit;
    }
};
