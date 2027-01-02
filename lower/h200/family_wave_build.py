"""Generate an isolated tagged CPU/CUDA worker from the pinned engine."""
from global_palette import change,source


def generate():
    s,sep,_=source(True).partition('int main(int argc,char** argv) try')
    if not sep:raise ValueError('missing main')
    s=change(s,'if (!merge) std::cout<<"hit "<<f',
               'if (!merge) std::cout<<"hit "<<(U(n.path[11])>>4)<<\' \'<<f')
    s=change(s,'U pending=0;','U pending=0;\n    L calls=0;')
    s=change(s,'const U limit=reverse?radius:depth;',
             'const U limit=reverse?radius:depth;\n        if (!reverse) ++calls;')
    # CPU workers have separate output streams. The GPU host still emits
    # directly, and tags each hit before it leaves the shared frontier.
    s=change(s,'struct Search {','struct Search {\n    std::ostream* output=&std::cout;')
    a,b=s.split('    void emit(',1)
    return a+'    void emit('+b.replace('std::cout','(*output)')+'\n#include "family_wave.hpp"\n'


if __name__=='__main__':print(generate())
