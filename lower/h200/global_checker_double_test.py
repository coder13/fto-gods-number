"""Audit the double-centre screen, recompute exact symmetry tiers, replay the handoff."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from operator import itemgetter
import os
from pathlib import Path
from struct import pack
from subprocess import run
from tempfile import TemporaryDirectory

from audit_rows import native_end,physical_maps,physical_play
from global_checker_double import payload, ROOT
from global_checker_double_lean import read, render
from global_checker_route import A,B,B_SITES,factor
from global_checker_strata import ledger
from model import group_actions, moves, parity, require, solved, step
from positive import convert, stickers32
from run import parse
from symmetry_census import edge_groups, invert, corners, orbits

CANDIDATES = ROOT/'global-checker-double-candidates.tsv'
HANDOFF = ROOT/'global-checker-double6-handoff.tsv'
ARCHIVE = ROOT/'global-checker-double-targets.txt'
INDEX = {6:'e1850e2d0f11f8cd9e694743875fa52f5c3a0a6792442683f846d4aaba053bda',
         7:'8ab1f9e4de3c1bb2b2e6627e21c7ff0d77ff4eb6b2f7ed664bca058e87f16b3d',
         8:'da8d85bef6710a0f27dfff61902d1eb60e18599175dc4ddfec8b17ef3f280d25'}


def population():
    # Use subgroup inversion on the *edge* side, independently of
    # constructing the native table by fixing the corner row first.
    result = Counter()
    for h,n in edge_groups().items():
        for k,v in invert(h,corners).items():
            result[len(k)] += n*(576//len(h))*v
    require(sum(result.values())==239500800*11520,'oriented mass')
    return orbits(result)


def sector():
    a_sites = tuple(i for i in range(36,60) if i not in B_SITES)
    def core(faces,sites):
        h,_ = factor(faces,set(range(24))|set(sites))
        return {p[:24]:p for p in h}
    v,t = core(A,B_SITES),core(B,a_sites)
    require(v.keys()==t.keys() and len(v)==11520,'corner projection')
    z, = [x for x in v if any(i!=j for i,j in enumerate(x))
          and all(step(x,m[:24])==step(m[:24],x) for m in moves)]
    require(step(z,z)==bytes(range(24)),'not an involution')
    indices = {}
    for c,p in v.items():
        target = bytearray(solved)
        target[:24]=step(solved,c)
        for row,sites in ((v,B_SITES),(t,a_sites)):
            q=row[step(c,z)]
            for i in sites:
                target[i]=solved[q[i]]
        indices[bytes(target[36:])]=bytes(target[:24])
    require(len(indices)==len(set(indices.values()))==11520,'both projections injective')
    return indices


def candidates():
    sect = sector()
    done,_ = ledger(None)
    earlier = [b for b in done if b[12:] in sect]
    require(len(earlier)==232,'solved-body overlap')
    acts = [(itemgetter(*p),c+bytes(196)) for p,c in group_actions()]
    known=Counter()
    for b in earlier:
        x=sect[b[12:]]+b
        known[sum(bytes(get(x)).translate(c)==x for get,c in acts)]+=1
    seen=set()
    hist=Counter()
    expected={}
    for i,line in enumerate(CANDIDATES.read_text().splitlines()):
        h,key = line.split()
        x=bytes.fromhex(key)
        require(sect.get(x[36:])==x[:24] and sorted(x[24:36])==list(range(24,36))
                and not parity(x[24:36]),'invalid candidate')
        orbit={bytes(get(x)).translate(c) for get,c in acts}
        require(len(orbit)*int(h)==576 and all(sect.get(v[36:])==v[:24] for v in orbit),
                'stabilizer or sector')
        name=min(v[24:] for v in orbit)
        require(name not in seen and name not in done,'duplicate or solved body')
        seen.add(name);hist[int(h)]+=1
        if int(h)>=6:
            expected['double'+str(i)]=x
    count=0
    for s in HANDOFF.read_text().splitlines():
        ref,key,raw=s.split()
        seq=parse(raw)
        x=expected.pop(ref)
        require(x==bytes.fromhex(key)==native_end(solved,seq)
                and convert.project(physical_play(stickers32.SOLVED,seq,physical_maps()))==x,
                'scramble mismatch')
        count+=1
    require(not expected and count==101 and hist=={4:1361,6:101},'handoff size')
    print('replayed',count,'scrambles in both models and checked',len(seen),'orbits',flush=True)
    return known


def certificate(counts,known):
    report = (ROOT/'global-checker-double8.txt').read_text().splitlines()
    def entries(tag,lines=report):
        return [[int(t) for t in line.split()[1:]] for line in lines if line.startswith(tag+' ')]
    levels = entries('tier')
    raw = entries('mass')
    require([(g,d) for g,d,*_ in raw]==[(g,d) for d in range(9) for g in range(2)]
            and all(0<=p<=a and 0<=n<=m and bool(p)==bool(checks)
                    for g,d,m,n,a,p,checks in raw),'raw controls')
    require([k for k,*_ in levels]==sorted(counts),'missing tier')
    rows = []
    for k,b,h,j in levels:
        require(b==known[k] and 0<=j<=min(b,h) and (counts[k]-b-h+j)>=0 and 48%k==0,
                'invalid tier')
        rows.append([k,counts[k],b,h,j,counts[k]-b-h+j])
    targets=ARCHIVE.read_text().splitlines()
    require(entries('candidates',targets)==rows[1:] and entries('written',targets)==[[4,1462]],
            'cycle enumeration')
    require(entries('source',targets)==[[sum(r[3] for r in rows),entries('checksum')[0][0]]],
            'source identity')
    def quantities(i):
        return [sum(r[i] for r in rows),sum(r[i]*(48//r[0]) for r in rows)]
    for i,tag in [(1,'population'),(2,'known'),(3,'covered'),(4,'overlap')]:
        data = entries(tag)
        require((len(data)==1 if i<3 else [r[0] for r in data]==[1,2,3]) and
                quantities(i)==[sum(x[-j] for x in data) for j in [2,1]],'weighted sum')
    lean = (ROOT.parents[2]/'lean/Fto/Lower/GlobalCheckerDouble.lean').read_text()
    for k,n,b,h,j,_ in rows:
        require(f'⟨{k},{n},{b},{h},{j}⟩' in lean,'Lean row')
    require(all(str(v) in lean for v in quantities(5)),'Lean residual')
    print('candidates outside both',*quantities(5),'(orbits, positions)',flush=True)


def native(tmp,full,direct):
    model = payload()
    def build(stem):
        binary=tmp/stem
        run([os.environ.get('CXX','c++'),'-O3','-std=c++17','-march=native',
             str(ROOT.parent/f'global_checker_{stem}.cpp'),'-o',str(binary)],check=True)
        return str(binary)
    exe=build('double')
    idx=tmp/'index.bin'
    for d in ([6,7,8] if full else [6]):
        report=(ROOT/f'global-checker-double{d}.txt').read_bytes()
        def search(arg):
            p=run([exe,str(d),arg],input=model,stdout=-1,check=True)
            require(p.stdout==report,'different coverage report')
        search(str(idx))
        require(sha256(idx.read_bytes()).hexdigest()==INDEX[d],'different index')
        if direct or d==6:
            search('--direct')
        print('native check',d,flush=True)
    if full:
        from global_checker_panels import edges
        high=sorted(x for group in edges()[1].values() for x in group)
        data=model+pack('<I',len(high))+b''.join(high)
        for side,mode in enumerate(['aligned','opposite']):
            out=tmp/'solutions.tsv'
            p=run([exe,'8','-',str(out),f'--{mode}-high'],input=data,stdout=-1,check=True)
            require(p.stdout==(ROOT/f'global-checker-{mode}-high8.txt').read_bytes() and
                    out.read_bytes()==(ROOT/f'global-checker-route{side}.tsv').read_bytes(),
                    'filtered search reproduction')
        out = tmp/'candidates.tsv'
        p = run([build('double_targets'),str(idx),str(out),'4'],input=model,stdout=-1,check=True)
        require(p.stdout==ARCHIVE.read_bytes() and out.read_bytes()==CANDIDATES.read_bytes(),
                'candidate reproduction')


if __name__=='__main__':
    args=ArgumentParser(description=__doc__)
    args.add_argument('--full',action='store_true')
    args.add_argument('--direct',action='store_true')
    args.add_argument('--reports-only',action='store_true')
    opts=args.parse_args()
    certificate(population(),candidates())
    starts,answers,pool=read()
    lean=ROOT.parents[2]/'lean/Fto/Lower/GlobalCheckerDoubleExamples.lean'
    require(lean.read_text()==render(starts,answers),'Lean example binding')
    print('separate positives',len(answers),'remaining shortlist',len(pool),flush=True)
    if not opts.reports_only:
        with TemporaryDirectory() as tmp:
            native(Path(tmp),opts.full,opts.direct)
