// Standalone CPU check of the actual reverse filter against unrestricted turns.
#define main worker_main
#include "engine.cu"
#undef main

int main() {
    Search s{};
    std::cin.read(reinterpret_cast<char*>(&s.model),sizeof(Model));
    check(std::cin && std::cin.peek()==EOF,"need binary model on stdin");
    s.radius=s.depth=4;
    s.batch=1024;
    s.setup(false);
    s.buildFilters();
    L count=0;
    for (const Row& frame : s.model.frame) {
        for (U code=0; code<65536; ++code) {
            Node n{frame,{}};
            for (U d=0; d<4; ++d) {
                n=child(s.model,n,d,(code>>(4*d))&15);
                if (code>>(4*d+4)) continue;
                L h=key(s.model,Map{},n.s);
                for (U r=d+1; r<=4; ++r)
                    check(bloom(s.tables.f[r],h,false),"missing reverse suffix");
                ++count;
            }
        }
    }
    std::cout<<count<<" raw nonempty paths through depth four across 12 frames passed\n";
}
