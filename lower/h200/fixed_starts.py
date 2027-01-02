"""Convert fully fixed rows to normalized physical starts for CPU screening."""
from model import witness,solved,step,play,require
from positive import convert,stickers32
from run import parse
import sys
from multiprocessing import Pool

def export(job):
    line,fixed=job
    n,g,w=line.split()
    i,h,count,*corners=fixed.split()
    require(g==h and len(corners)==int(count),'metadata')
    turns={convert.move(m):p for m,p in stickers32.moves().items()}
    base=parse(w)
    body=play(solved,base)[24:]
    out=[]
    for key in corners:
        c=bytes.fromhex(key)
        x=stickers32.SOLVED
        for m in witness(base,c):
            x=step(x,turns[m])
        require(convert.project(x)==c+body,'wrong scramble')
        for r in stickers32.frames():
            y=step(x,r)
            if convert.project(y)[:4]==solved[:4]:
                out.append(''.join(map(str,y))+' '+i+' '+key)
                break
        else: raise ValueError('frame')
    return out

if __name__=='__main__':
    seen=set()
    with Pool(14) as pool:
        for batch in pool.imap(export,zip(open(sys.argv[1]),open(sys.argv[2]),strict=True)):
            for row in batch:
                require(row[:72] not in seen,'duplicate')
                seen.add(row[:72])
                print(row)
