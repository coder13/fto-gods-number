"""Reconcile the two positive ledgers, check the 21-turn root and price ball covers."""
import argparse
from collections import Counter
from hashlib import sha256
import gzip
import json
import os
from pathlib import Path
import subprocess

from audit_rows import corners, native_end
from emit_lean_family import packed
from global_gaps import ROOT as R, selected, starts, answers
from ledger import verify
from model import frames, moves, require, solved, step
from neighbor_seeds import canonical, transform_body
from run import parse


def root_proof(d, b):
    raw = (d/(b.hex()+'.txt')).read_bytes()
    _,_,key,n,budget,_,_ = verify(-1,gzip.compress(raw,mtime=0))
    require(key==b.hex() and n==11520 and budget<=21,'anchor proof')
    paths = [parse(w) for w in raw.decode().splitlines()[1:]]
    goals = packed(frames.index(native_end(x+b,w)) for x,w in zip(sorted(corners()),paths,strict=True))
    cols = ',\n'.join(packed(c) for c in zip(*(bytes(w).ljust(21,b'\xff') for w in paths),strict=True))
    src = f"""import Fto.Lower.GlobalRadius
namespace Fto.Examples.Refresh
open Fto.Lower
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000
set_option exponentiation.threshold 200000
def base : State := readSite {packed(solved[:24]+b)}
def goals : Nat := {goals}
def turns : List Nat := [{cols}]
theorem valid : Sliced.good ⟨11520, GlobalFamily.rows base, goals, turns⟩ = true :=
  by decide +kernel
theorem radiusTwo {{s : State}} (hs : legal s) (h : GlobalRadius.Nearby base 2 s) :
    within s 23 :=
  GlobalRadius.cover (n:=21) base (by decide +kernel) goals turns valid (by decide) hs h
theorem anchor {{s : State}} (hs : legal s) (hb : Fibre.sameBase s base) : within s 21 :=
  GlobalRadius.cover (n:=21) (r:=0) base (by decide +kernel) goals turns valid
    (by decide) hs ⟨[],base,by decide,Orbit.From.start rfl,hb⟩
#print axioms anchor
#print axioms radiusTwo
end Fto.Examples.Refresh
""".encode()
    (d/'Anchor.lean').write_bytes(src)
    p = subprocess.run(['lean','-j1','--stdin'],input=src,cwd=R.parents[2]/'lean',
                       env=os.environ,capture_output=True)
    log = (p.stdout+p.stderr).decode()
    expected = ' '.join(f"'Fto.Examples.Refresh.{name}' depends on axioms: [propext, Classical.choice, Quot.sound]"
                        for name in ('anchor','radiusTwo'))
    require(p.returncode==0 and ' '.join(log.split())==expected,log[:1600])
    return dict(body=b.hex(),ledger_sha256=sha256(raw).hexdigest(),lean_sha256=sha256(src).hexdigest(),
                lengths={str(k):v for k,v in sorted(Counter(map(len,paths)).items())})


def lower_limits(positions):
    # An anchor covers at most 48 images of its body modulo rotations,
    # 11520 corners per body and one descendant per normal prefix.
    layers = [1,16,208]
    for d in range(3,13):
        layers.append(12*(layers[-1]+layers[-2]))
    out = {}
    for radius in range(13):
        routes = sum(layers[:radius+1])
        cap = 48*11520*routes
        needed = (positions+cap-1)//cap
        out[radius] = dict(required_anchor_bound=23-radius,normal_prefixes=routes,
                           minimum_anchors=needed,ms_per_anchor_in_720h=2592000000/needed)
    return out


def report(d):
    previous = json.loads((R/'global-splice-counts.json').read_text())
    before = previous['updated']
    original = {bytes.fromhex(row.split()[0]) for row in (R/'global-ring-completed.tsv').read_text().splitlines()}
    splice = {bytes.fromhex(json.loads(row)['body']) for row in (R/'global-splice-proofs.jsonl').read_text().splitlines()}
    proofs = [json.loads(row) for row in (R/'family-wave/reach-proofs.jsonl').read_text().splitlines()]
    checked = {bytes.fromhex(row['body']):row['ledger_sha256'] for row in proofs}
    require(len(checked)==len(proofs)==20 and len(original|splice)==before['complete_native']
            and checked.keys().isdisjoint(original|splice),'duplicate coverage')
    blocks = (d/'new.txt').read_bytes().split(b'FTO1 ')
    require(blocks[0]==b'' and len(blocks)==21,'broken archive')
    seen = {}
    for chunk in blocks[1:]:
        raw = b'FTO1 '+chunk
        b = bytes.fromhex(chunk.splitlines()[0].decode())
        seen[b] = sha256(raw).hexdigest()
    require(checked==seen,'wave ledger digest')
    complete = {}
    for row in (d/'completed.tsv').read_text().splitlines():
        key,h,_ = row.split()
        b = bytes.fromhex(key)
        require(b not in complete and canonical(b)[0]==b and
                sum(transform_body(b,g)==b for g in range(576))==int(h),'body orbit')
        complete[b] = int(h)
    require(set(complete)==original|splice|checked.keys(),'unaccounted complete families')
    row, = [s for s in (d/'counts.txt').read_text().splitlines() if s.startswith('union ')]
    touched,done,positive,classes = map(int,row.split()[1:])
    require(len(complete)==done and before['positions_within_23']<=positive and
            before['covered_state_orbits']<=classes,'union check')
    census = json.loads((R/'symmetry-census.json').read_text())['full_state_classes_by_stabilizer']
    mass = sum(48//int(h)*n for h,n in census.items())
    strata = {}
    for r in (d/'strata.tsv').read_text().splitlines():
        k,pos,count,closed,partial = map(int,r.split())
        require(k not in strata and pos*k==48*count and count<=census[str(k)],'stratum')
        strata[k] = pos,count,closed,partial
    require(sum(t[0] for t in strata.values())==positive and sum(t[1] for t in strata.values())==classes
            and strata[1][2:]==(done,touched-done),'count mismatch')
    thresholds = {}
    for key,v in json.loads((R/'global-budget.json').read_text())['symmetry_thresholds'].items():
        h = int(key)
        left = v['orbits_before_coverage']-sum(row[1] for k,row in strata.items() if k>=h)
        bodies = v['eligible_before_coverage']-strata[h][2]
        require(0<=bodies<=left,'threshold')
        thresholds[h] = dict(remaining_orbits=left,remaining_families=bodies)
    b = bytes.fromhex((d/'roots21.txt').read_text().strip())
    proof = root_proof(d,b)
    ball = {b}
    proof['levels'] = []
    for radius in range(3):
        if radius:
            ball |= {canonical(step(solved[:24]+x,m)[24:])[0] for x in ball for m in moves}
        proof['levels'].append(dict(radius=radius,bodies=len(ball),
                                    positions=sum(48//complete[x]*11520 for x in ball)))
    graph = {bytes.fromhex(line.split()[0]) for line in (R/'family-wave/reach-graph.tsv').read_text().splitlines()}
    require(ball==graph and checked.keys()<=ball,'different body ball')
    old = selected(R/'global-ring-gaps.tsv',128)
    gaps = selected(d/'gaps.tsv',128)
    require(all(b in complete or (b in gaps and set(gaps[b])<=set(rows)) for b,rows in old.items()),
            'coverage lost on tracked gaps')
    residual = {x for rows in gaps.values() for x in rows}
    require(answers([R/'global-splice-answers.tsv']).keys().isdisjoint(residual),'missing splice')
    targets = list(starts(R/'global-gaps-targets.tsv'))
    pending = []
    for line in (R/'global-splice-pending.tsv').read_text().splitlines():
        name = line.split()[0]
        if targets[int(name[3:])][0] in residual:
            pending.append(name)
    return dict(complete_native=done,incomplete=before['total_families']-done,
                total_families=before['total_families'],partially_covered=touched-done,
                untouched=before['total_families']-touched,positions_within_23=positive,
                unknown_positions=mass-positive,covered_state_orbits=classes,
                unknown_state_orbits=sum(census.values())-classes,
                added_since_splice=positive-before['positions_within_23'],
                symmetry_thresholds=thresholds,tracked_pending=pending,
                near_complete_families=len(gaps),near_complete_gaps=len(residual),
                anchor=proof,ball_only_schedule=lower_limits(mass-positive))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--anchor-only',action='store_true')
    args=parser.parse_args()
    if args.anchor_only:
        proof=json.loads((R/'global-refresh-report.json').read_text())['anchor']
        b=bytes.fromhex(proof['body'])
        args.folder.mkdir(exist_ok=False)
        (args.folder/(b.hex()+'.txt')).write_bytes(gzip.decompress((R/'global-refresh-anchor.gz').read_bytes()))
        actual=root_proof(args.folder,b)
        require(all(proof[k]==v for k,v in actual.items()),'anchor mismatch')
        print(json.dumps(actual,indent=2))
    else:
        print(json.dumps(report(args.folder),indent=2))
