"""Test exact all-corner coverage in free checkerboard blocks."""
from hashlib import sha256
from pathlib import Path
from itertools import product
from functools import cache
from operator import itemgetter
from tempfile import TemporaryDirectory
from time import perf_counter
import gzip
import json
import subprocess
import argparse

from model import solved, identity, moves, rotations, step, group_actions, require, corner_tree, play
from neighbor_certificate import rename_moves
from neighbor_seeds import canonical
from ledger import verify
from run import parse

HERE=Path(__file__).resolve().parent
FIX=HERE/'results/neighbors-20261231'
F=((0,1,2,5),(3,4,6,7))
COR=sorted(corner_tree())
ACTIONS=group_actions()


def inputs():
    manifest=json.loads((FIX/'manifest.json').read_text())['certificates']
    parents=json.loads((FIX/'provenance.json').read_text())['certificates']
    roots=[]
    raw={}
    for i,entry in enumerate(manifest):
        buf=(FIX/entry['file']).read_bytes()
        require(sha256(buf).hexdigest()==entry['sha256'],'archive')
        raw[1438+i]=buf
        source=parents[entry['orbit_sha256']]
        n,m=source['source'],source['move']
        raw[n]=(HERE/f'results/runpod-a40/target-ledgers/{n}.txt.gz').read_bytes()
        base=bytes.fromhex(gzip.decompress(raw[n]).splitlines()[0].split()[1].decode())
        target,g=canonical(step(solved[:24]+base,moves[m])[24:])
        require(target.hex()==entry['body'] and len({step(c,step(solved[:24]+target,p[24:]))
                    for p,c in ACTIONS})==576,'free body')
        side=int(rename_moves(g)[m]%8 in F[1])
        roots.append((1438+i,target,side))
    require(len(roots)==8 and len(raw)==13,'fixture size')
    return roots,raw


@cache
def group(side):
    # The edge coordinate is four independent ternary turns. Remove these
    # and their accompanying centre turns to get the corner action.
    trits=[]
    for digits in product(range(3),repeat=4):
        w=[m+8*(d-1) for m,d in zip(F[side],digits[::-1]) if d]
        y=play(identity,w)
        fixed=(36,37,38,39,40,41,42,43,44,51,52,53) if side else (45,46,47,48,49,50,54,55,56,57,58,59)
        trits.append(bytes(j if j<24 or j in fixed else y[j] for j in range(60)))
    core=[identity]
    seen={identity[:24]:0}
    for x in core:
        for j in range(8):
            m=F[side][j%4]+8*(j//4)
            y=step(x,moves[m])
            z=step(y,trits[(2-j//4)*3**(j%4)])
            if z[:24] not in seen:
                seen[z[:24]]=len(core)
                core.append(z)
            require(core[seen[z[:24]]]==z and step(z,trits[(1+j//4)*3**(j%4)])==y,'coordinate')
    require(len(core)==11520,'core')
    return core,trits


def sources(root,side,labels):
    core,trits=group(side)
    x=solved[:24]+root
    edge={step(x,t[24:36]):j for j,t in enumerate(trits)}
    colours={step(x,t[36:]):i for i,t in enumerate(core)}
    require(len(edge)==81 and len(colours)==11520,'nonfree checkerboard action')
    matches=[]
    for n,b in sorted(labels.items()):
        for g,(p,c) in enumerate(ACTIONS):
            y=step(c,step(solved[:24]+b,p[24:]))
            j=edge.get(y[:12])
            if j is None:continue
            t=trits[j]
            inv=bytes(t.index(i) for i in identity)
            i=colours.get(step(solved[:24]+y,inv[36:]))
            if i is not None:
                require(step(step(x,core[i]),t)[24:]==y,'source alignment')
                matches.append((n,g,i*81+j))
    return matches


def prepare(folder,raw,roots,heldout=False,sample=None):
    data={}
    labels={}
    for n,buf in raw.items():
        header,*lines=gzip.decompress(buf).decode().splitlines()
        labels[n]=bytes.fromhex(header.split()[1])
        if not heldout or n<1438:
            data[n]=dict(zip(COR,lines,strict=True))
    rows=COR if sample is None else sorted(COR,key=lambda x:sha256(x).digest())[:sample]
    def digits(k,c):
        v=data[k][c]
        if isinstance(v,str):
            v=bytes(parse(v))
            require(len(v)<=23,'source length')
            data[k][c]=v
        return v
    classes={}
    with (folder/'blocks').open('wb') as f:
        f.write(solved+b''.join(moves+rotations))
        for n,b,side in roots:
            matches=sources(b,side,labels)
            peers={k for k,g,h in matches if k>=1438 and
                   {a%8 for a in (rename_moves(g)[f] for f in F[roots[k-1438][2]])}==set(F[side])}
            require(n in peers,'unaligned base')
            classes[n]=peers
            if heldout:
                matches=[item for item in matches if item[0]<1438]
            print('sources',n,side,len(matches),sorted({k for k,g,h in matches}),flush=True)
            core,_=group(side)
            f.write(bytes([side])+len(matches).to_bytes(4,'little'))
            for k,g,h in matches:
                p,c=ACTIONS[g]
                tr=bytes(rename_moves(g))+bytes(range(16,256))
                # Row i is the corner pattern of the root before applying h.
                col=core[h//81]
                inv=bytes(p[:24].index(i) for i in range(24))
                get=itemgetter(*step(col,inv))
                uncolour=bytes(c.index(i) for i in identity)+bytes(range(60,256))
                f.write(h.to_bytes(4,'little'))
                block=bytearray()
                for row in rows:
                    v=digits(k,bytes(get(row)).translate(uncolour))
                    w=v.translate(tr)
                    block.extend(w.ljust(23,b'\xff'))
                require(len(block)==23*len(rows),'stream width')
                f.write(block)
    require(all(classes[i]==peers for peers in classes.values() for i in peers),'block equivalence')
    digest=sha256((folder/'blocks').read_bytes()).hexdigest()
    if sample is None:
        require(digest==('38722f19592a3a47169babbd1bacfb0e74794bed6052c25c05f800d5c2a8c7eb'
                         if heldout else '17832d323ecd6fb516470af85e28e7eca1e6e5adcf07970797a6aa4f0eea9342'),
                'route input digest')
    print('block input SHA-256',digest,flush=True)
    return classes


def summarize(text,classes,roots,heldout):
    prior={bytes.fromhex(line.split()[0]) for line in
           (HERE/'results/global-return-completed.tsv').read_text().splitlines()}
    complete=set()
    partial=set()
    panels={}
    for (n,b,s),line in zip(roots,text.splitlines()[3:],strict=True):
        require(line.startswith(f'id {n} '),'panel order')
        core,trits=group(s)
        tokens=line.split(' within ')[1].split()
        require(len(tokens)==int(tokens[0])+1,'results')
        rows=set()
        for token in tokens[1:]:
            v,gaps=map(int,token.split('/'))
            y=step(step(solved[:24]+b,core[v//81]),trits[v%81])
            k=canonical(y[24:])[0]
            rows.add((k,gaps))
            (partial if gaps else complete).add(k)
        j=min(classes[n])
        require(rows==panels.setdefault(j,rows),'same block, different results')
    require(len(prior)==2541 and len(panels)==5 and (complete|partial)<=prior,'unexpected coverage')
    require((len(complete),len(partial-complete))==((12,2) if heldout else (13,1)),
            'unexpected coverage')
    recovered=[n for n,b,s in roots if b in complete]
    require(recovered==[n for n,b,s in roots if n!=1442 or not heldout],'recovered targets')
    print('recovered',recovered)
    print('distinct blocks',sorted(panels),'canonical complete',len(complete),
          'partial only',len(partial-complete),'additional',len(complete-prior))


def screen(text,classes,roots,reference):
    prior={bytes.fromhex(line.split()[0]) for line in
           (HERE/'results/global-return-completed.tsv').read_text().splitlines()}
    remaining=set()
    ref=reference.read_text().splitlines()[3:] if reference else [None]*len(roots)
    for (n,b,s),line,check in zip(roots,text.splitlines()[3:],ref,strict=True):
        require(line.startswith(f'id {n} '),'probe order')
        core,trits=group(s)
        tokens=line.split(' possible ')[1].split()
        possible=set(map(int,tokens[1:]))
        require(len(possible)==int(tokens[0]),'possible set')
        if check:
            require(check.startswith(f'id {n} '),'reference order')
            confirmed={int(w.split('/')[0]) for w in check.split(' within ')[1].split()[1:]
                       if w.endswith('/0')}
            require(confirmed<=possible,'dropped a known completion')
        # The first unknown is enough to schedule this block. Rejection
        # requires checking every survivor against the archived body list.
        for v in sorted(possible):
            y=step(step(solved[:24]+b,core[v//81]),trits[v%81])
            if canonical(y[24:])[0] not in prior:
                remaining.add(min(classes[n]))
                break
    print('blocks requiring full check',sorted(remaining),'out of',len({min(v) for v in classes.values()}))


def run(folder,compare,heldout,sample,reference):
    start=perf_counter()
    roots,raw=inputs()
    for n,buf in raw.items():
        if not heldout or n<1438:verify(n,buf)
    t=perf_counter()
    print('dual replays seconds',round(t-start,4),flush=True)
    classes=prepare(folder,raw,roots,heldout,sample)
    print('prepare seconds',round(perf_counter()-t,4),flush=True)
    subprocess.run(['c++','-O3','-std=c++17','-march=native',HERE/'family_wave_ball.cpp',
                    '-o',folder/'ball'],check=True)
    t=perf_counter()
    with (folder/'blocks').open('rb') as fp:
        opts=['0','--probe',str(sample)] if sample else ['16']+(['--compare'] if compare else [])
        result=subprocess.check_output([folder/'ball',*opts],
                                       stdin=fp,text=True)
    print(result,end='')
    (folder/'report.txt').write_text(result)
    if sample:screen(result,classes,roots,reference)
    else:summarize(result,classes,roots,heldout)
    print('native run plus canonicalization seconds',round(perf_counter()-t,4))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path)
    p.add_argument('--compare',action='store_true',help='also scan every body with two row orders')
    p.add_argument('--heldout',action='store_true',help='use only the five upstream ledgers')
    p.add_argument('--probe',type=int,help='use a subset of normalized rows to reject unproductive blocks')
    p.add_argument('--reference',type=Path,help='check probe against a previous full report.txt')
    args=p.parse_args()
    if args.probe is not None and (args.compare or not 1<=args.probe<=11520):
        p.error('choose a probe size from 1 to 11520 without --compare')
    if args.reference and not args.probe:p.error('--reference needs --probe')
    if args.output:
        args.output.mkdir(parents=True)
        run(args.output.resolve(),args.compare,args.heldout,args.probe,args.reference)
    else:
        with TemporaryDirectory() as d:run(Path(d),args.compare,args.heldout,args.probe,args.reference)
