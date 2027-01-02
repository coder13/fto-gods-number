"""Check the stronger named-triple baseline on the 155 archived template hits.

Use the existing edge-only meet in the middle. For each route replay the
original names. A named triple passes if one route solves its three sites
and the entire edge row. Different triples can pass on different routes.
"""
from pathlib import Path
import subprocess
import sys

from branches import HITS
from model import frames, moves, require, solved, tables

PAD = bytes(196)
PULL = {ord(format(m,'x')):p for m,p in enumerate(moves)}


def controls(folder):
    data = [line.split() for line in HITS.read_text().splitlines()]
    edges = [''.join(format(i-24,'x') for i in bytes.fromhex(row[2])[:12]) for row in data]
    model = folder/'model'
    model.write_bytes(tables())
    path = folder/'edge.out'
    with path.open('wb') as output:
        subprocess.run([folder/'join',model,'9','5','2'],stdout=output,check=True,
                       input=('\n'.join(edges)+'\n').encode())
    results = []
    with path.open('rb') as hits:
        require(next(hits).split()[:2]==[b'index',b'486945'],'backward words')
        for e,(_,_,body,d,t) in zip(edges,data,strict=True):
            require(next(hits).split()==[b'begin',e.encode()],'edge order')
            start = solved[:24]+bytes.fromhex(body)
            limit = int(d)
            seen = used = mask = 0
            grouped = named = 99
            for line in hits:
                row = line.split()
                if row[0]==b'done':
                    require(int(row[3])==seen,'join count')
                    break
                require(row[0]==b'hit','join tag')
                seen += 1
                word = b'' if row[2]==b'-' else row[2]
                if len(word)>limit:
                    continue
                used += 1
                y = start
                for z in word:
                    y = PULL[z].translate(y+PAD)
                goal = frames[int(row[1])]
                require(y[24:36]==goal[24:36],'edge replay')
                if y[36::3]==y[37::3]==y[38::3]:
                    grouped = min(grouped,len(word))
                if y[36:]==goal[36:]:
                    named = min(named,len(word))
                if mask!=255:
                    for i in range(8):
                        j = 36+i*3
                        if y[j:j+3]==goal[j:j+3]:
                            mask |= 1<<i
            else:
                raise ValueError('missing join end')
            require(grouped==int(t) and (named>limit or mask==255),'template distance')
            results.append((used,mask,named))
        require(not hits.read(),'unexpected join records')
    return results


if __name__=='__main__':
    for row in controls(Path(sys.argv[1])):
        print(*row)
