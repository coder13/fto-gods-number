"""Probe frozen residual targets against a factored symbolic region, read-only."""
import argparse, gzip, hashlib, json, struct, subprocess, sys, tempfile, time
from pathlib import Path

START=time.perf_counter()
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT))
from model import corner_tree, group_actions, identity, moves, play, solved, step, undo
from extend23 import check, inverse
from inverse_six_test import conjugate

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('factors',type=Path)
    p.add_argument('indexed_remaining',type=Path)
    p.add_argument('body_remaining',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--extra-loops',type=Path,help='additional verified body-preserving corner scrambles, each at most 18 turns')
    a=p.parse_args()
    if a.output.exists():p.error('fresh output required')
    # The index uses canonical body rows and lexically sorted corner ranks.
    corners=sorted(corner_tree())
    gaps=[bytes.fromhex(s.split()[0]) for s in (ROOT/'results/global-return-gaps.tsv').read_text().splitlines()]
    with gzip.open(a.indexed_remaining,'rt') as f:
        indexed=[(f'index:{r}:{c}',corners[int(c)]+gaps[int(r)])
                 for r,c in (line.split() for line in f)]
    body=[(f'body6576:{i}',bytes.fromhex(x))
          for i,x in (line.split() for line in a.body_remaining.read_text().splitlines())]
    targets=indexed+body
    if any(len(x)!=60 for _,x in targets):raise ValueError('target length')
    raw=a.factors.read_bytes();off=576*120
    nk=struct.unpack_from('<I',raw,off)[0];off+=4
    ks=[raw[off+24*i:off+24*(i+1)] for i in range(nk)];off+=24*nk
    nb=struct.unpack_from('<I',raw,off)[0];off+=4
    if (nk,nb)!=(225,485857) or len(raw)!=off+60*nb:raise ValueError('factor layout')
    bank_words=None
    factor_input=a.factors
    if a.extra_loops:
        atoms=[tuple(int(c,16) for c in line) for line in
               (ROOT.parents[1]/'upper/construct23/corner-loops/loops.tsv').read_text().splitlines()]
        bank={}
        for w in [()]+atoms+[a+b for a in atoms for b in atoms]:
            c=play(solved,w)[:24]
            if c not in bank or (len(w),w)<(len(bank[c]),bank[c]):bank[c]=w
        if list(bank)!=ks:raise ValueError('original bank order mismatch')
        for line in a.extra_loops.read_text().splitlines():
            w=tuple(int(c,16) for c in line)
            if len(w)>18:raise ValueError('loop budget')
            x=play(solved,w)
            if x[24:]!=solved[24:]:raise ValueError('loop body')
            check(x,undo(w),18)
            c=x[:24]
            if c not in bank or (len(w),w)<(len(bank[c]),bank[c]):bank[c]=w
        ks=list(bank);bank_words=list(bank.values())
    def factor(i):
        j=off+60*i
        return raw[j:j+36],raw[j+36:j+60]
    # Positive controls are independently constructed from individual factors.
    controls=[]
    for i in range(32):
        b,perm=factor((i*15127)%nb);k=ks[(i*37)%nk]
        controls.append(bytes(k[j] for j in perm)+b)
    group=group_actions()
    # Also exercise nonidentity frame transport of every control.
    for i,x in enumerate(controls[:]):
        perm,colour=group[(31*i+1)%len(group)]
        controls.append(step(inverse(colour),step(x,inverse(perm))))
    prepared=time.perf_counter()
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        subprocess.run(['c++','-O3','-std=c++17',str(HERE/'symbolic_region_probe.cpp'),
                        '-o',str(d/'probe')],check=True)
        compiled=time.perf_counter()
        if a.extra_loops:
            factor_input=d/'factors'
            factor_input.write_bytes(raw[:576*120]+struct.pack('<I',len(ks))+b''.join(ks)+
                                     struct.pack('<I',nb)+raw[off:])
        (d/'targets').write_bytes(b''.join(x for _,x in targets)+b''.join(controls))
        subprocess.run([d/'probe',factor_input,d/'targets',d/'out'],check=True,capture_output=True)
        data=(d/'out').read_bytes()
    scanned=time.perf_counter()
    if len(data)!=76*(len(targets)+len(controls)):raise ValueError('output size')
    rows=[]
    for i in range(len(targets)+len(controls)):
        rec=data[76*i:76*(i+1)]
        rows.append((rec[:60],struct.unpack_from('<iii',rec,60),struct.unpack_from('<i',rec,72)[0]))
    if any(h[0]<0 for _,h,_ in rows[len(targets):]):raise ValueError('positive control failed')
    for i in range(32):
        if rows[len(targets)+i][0]!=rows[len(targets)+32+i][0]:
            raise ValueError('transport control canonical mismatch')
    # Canonical output uses body followed by corners. The frozen indexed
    # representatives must agree with the independently computed canonical key.
    for (_,x),(key,_,_) in zip(indexed,rows):
        if key!=x[24:]+x[:24]:raise ValueError('indexed key not canonical')
    indexed_keys={k for k,_,_ in rows[:len(indexed)]}
    body_keys={k for k,_,_ in rows[len(indexed):len(targets)]}
    if len(indexed_keys)!=len(indexed) or len(body_keys)!=len(body):
        raise ValueError('duplicate target within stratum')
    hit_rows=[(name,x,h) for (name,x),(_,h,_) in zip(targets,rows) if h[0]>=0]
    # Reconstruct actual short scrambles for any hits. The factor file is
    # only a prefilter until these routes pass both physical models.
    witnesses=[]
    if hit_rows:
        if bank_words is None:
            atoms=[tuple(int(c,16) for c in line) for line in
                   (ROOT.parents[1]/'upper/construct23/corner-loops/loops.tsv').read_text().splitlines()]
            bank={}
            for w in [()]+atoms+[a+b for a in atoms for b in atoms]:
                c=play(solved,w)[:24]
                if c not in bank or (len(w),w)<(len(bank[c]),bank[c]):bank[c]=w
            bank_words=list(bank.values())
        wanted={factor(h[1]) for _,_,h in hit_rows}
        paths={}
        def visit(s,perm,w):
            item=(s[24:],perm[:24])
            if item in wanted and item not in paths:paths[item]=w
            if len(w)==5:return
            from model import allow
            for m in range(16):
                if not w or allow[16*w[-1]+m]:
                    visit(step(s,moves[m]),step(perm,moves[m]),w+(m,))
        visit(solved,identity,())
        if set(paths)!=wanted:raise ValueError('body path reconstruction')
        for name,x,(g,b,k) in hit_rows:
            perm,colour=group[g]
            u=paths[factor(b)];kw=bank_words[k]
            y=step(colour,step(x,perm))
            if y!=play(solved,kw+u):raise ValueError('alignment mismatch')
            turn=conjugate(perm);backturn=[turn.index(m) for m in range(16)]
            answer=[backturn[m] for m in undo(u)+undo(kw)]
            check(x,answer)
            witnesses.append(dict(target=name,solution=''.join(f'{m:x}' for m in answer)))
    overlap=len(indexed_keys&body_keys)
    hits_index=sum(h[0]>=0 for _,h,_ in rows[:len(indexed)])
    hits_body=sum(h[0]>=0 for _,h,_ in rows[len(indexed):len(targets)])
    report=dict(scope='Frozen indexed residual classes and body6576 residual only. '
                'Matches are new relative to those scoped ledgers; other partial inventories may overlap. '
                'No inference for the rest of the puzzle.',
                inputs={str(k):sha(v) for k,v in [('factors',a.factors),('indexed',a.indexed_remaining),
                        ('body',a.body_remaining),('gap_index',ROOT/'results/global-return-gaps.tsv')]},
                corner_bank_size=len(ks),extra_loops_sha256=sha(a.extra_loops) if a.extra_loops else None,
                indexed=dict(targets=len(indexed),body_projection_matches=sum(b for _,_,b in rows[:len(indexed)]),
                             matches=hits_index,remaining=len(indexed)-hits_index),
                body6576=dict(targets=len(body),body_projection_matches=sum(b for _,_,b in rows[len(indexed):len(targets)]),
                              matches=hits_body,remaining=len(body)-hits_body),
                overlap_between_strata=overlap,distinct_targets=len(indexed_keys|body_keys),
                distinct_new=len({key for key,h,_ in rows[:len(targets)] if h[0]>=0}),
                positive_controls=len(controls),dual_replayed=len(witnesses),
                seconds=dict(prepare=prepared-START,compile=compiled-prepared,
                             probe=scanned-compiled,total=time.perf_counter()-START),
                witnesses=witnesses)
    with a.output.open('x') as f:json.dump(report,f,indent=2);f.write('\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
