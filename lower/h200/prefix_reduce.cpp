// Exact canonical body under 576 supplied model actions. The first edge
// can always be labelled 24. Exactly one relabelling per site permutation
// does this, so at most 48 lex comparisons are needed per endpoint.
#include <array>
#include <cstdio>
#include <vector>
#include <cstdlib>
using Row=std::array<unsigned char,60>;
struct Action { Row p,c; };
static Action acts[576];
int main() {
    std::vector<int> choose[12][12];
    for(int j=0;j<576;j++){
        auto &a=acts[j];
        if(fread(a.p.data(),1,60,stdin)!=60 || fread(a.c.data(),1,60,stdin)!=60) return 1;
        for(int k=24;k<36;k++) if(a.c[k]==24) choose[a.p[24]-24][k-24].push_back(j);
    }
    for(auto &r:choose) for(auto &v:r) if(v.size()!=4) return 2;
    Row b{},best{};
    for(;;){
        auto n=fread(&b[24],1,36,stdin);
        if(!n) return ferror(stdin) ? 3:0;
        if(n!=36) return 4;
        int winner=-1;
        best[25]=255;
        for(int k=24;k<36;k++){
            if(b[k]<24 || b[k]>=36) return 5;
            for(auto j:choose[k-24][b[k]-24]){
                auto &a=acts[j];
                for(int i=25;i<60;i++){
                    auto x=a.c[b[a.p[i]]];
                    if(x>best[i]) break;
                    if(x<best[i]){
                        winner=j;
                        for(;i<60;i++) best[i]=a.c[b[a.p[i]]];
                        break;
                    }
                }
            }
        }
        if(winner<0 || putchar(winner&255)==EOF || putchar(winner>>8)==EOF) return 6;
    }
}
