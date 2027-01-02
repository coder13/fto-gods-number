"""Return shortest entrances for the two marked hexagons, given native move words."""
from tempfile import TemporaryDirectory
import sys
from check import cpp
from scan import ORDER
from model import solved, play, frames, require
from quotient import actions
from structure import NAMES


def marked(x):
    def cyclic(xs):
        i=xs.index(min(xs))
        return xs[i:]+xs[:i]
    return tuple(cyclic([x.index(i) for i in ORDER[j:j+3]]) for j in (6,9))+tuple(
        [i for i,k in enumerate(x) if k==colour] for colour in (38,41))


def query(exe,words,n=48):
    require(all(w and all(x in '0123456789abcdef' for x in w) for w in words),'native hex only')
    data=actions()[:31*(16+n)]+('\n'.join(words)+'\n').encode()
    log=exe(data,n)
    output=[]
    for w,line in zip(words,(s for s in log if s.startswith('route ')),strict=True):
        tag,incoming,d,word=line.split()
        suffix='' if word=='-' else word
        require(incoming==w and len(suffix)==int(d)<=10,'route record')
        end=play(solved,[int(i,16) for i in w+suffix])
        require(any(marked(end)==marked(f) for f in frames),'physical goal projection')
        output.append((w,int(d),word,' '.join(NAMES[int(x,16)] for x in suffix)))
    return output


if __name__=='__main__':
    words=sys.argv[1:] or [l.strip() for l in sys.stdin if l.strip()]
    with TemporaryDirectory() as tmp:
        for result in query(cpp(tmp,'quotient'),words):
            print(*result,sep='\t')
