"""Complete the solved-body class using a small CPU search and positive replay."""
import argparse
import gzip
from pathlib import Path
import subprocess
from audit_rows import extra_rows
from cpu_assist import position
from ledger import verify
from model import corner_tree,frames,group_actions,play,require,solved,step
from neighbor_certificate import rename_moves
from run import fmt,parse


def representatives():
    actions=[(p,c,rename_moves(g)) for g,(p,c) in enumerate(group_actions())
             if step(c,step(solved,p))[24:]==solved[24:]]
    require(len(actions)==48,'solved body stabilizer')
    seen=set()
    result=[]
    for row in sorted(corner_tree()):
        if row in seen: continue
        images={step(c,step(row,p[:24])):t for p,c,t in actions}
        seen.update(images)
        result.append((row,images))
    require(seen==set(corner_tree()),'corner partition')
    return sorted(result,key=lambda q:len(q[1]))


def checked_solved_body(path):
    data=path.read_bytes()
    record=verify(-1,data)
    require(record[2]==solved[24:].hex(),'wrong solved-body ledger')
    return record


def run(helper,root,ms):
    root.mkdir(parents=True,exist_ok=True)
    cases=representatives()
    remain=[r for r,images in cases if r!=solved[:24] and not (root/r.hex()).is_file()]
    print('corner orbits',len(cases),'to solve',len(remain),flush=True)
    if remain:
        raws=[position('-',r.hex()) for r in remain]
        with subprocess.Popen([str(helper.resolve()),'--in-memory','2',str(ms)],
                stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
            require(proc.stdout.readline().strip()=='ready','helper unavailable')
            for i,(r,raw) in enumerate(zip(remain,raws,strict=True)):
                print(raw,file=proc.stdin,flush=True)
                received,word=proc.stdout.readline().rstrip('\n').split('\t')
                require(received==raw,'stale reply')
                if word:
                    w=dict(extra_rows([raw+'\t'+word],solved[24:]))[r.hex()]
                    require(play(r+solved[24:],w) in frames,'invalid native solution')
                    (root/r.hex()).write_text(fmt(w))
                if i%25==0: print('tried',i+1,'saved',len(list(root.iterdir())),flush=True)
            proc.stdin.close()
            require(proc.wait()==0,'CPU helper failed')
    answers={}
    for r,images in cases:
        if r==solved[:24]: w=[]
        elif (root/r.hex()).is_file(): w=parse((root/r.hex()).read_text())
        else: continue
        for y,t in images.items():
            answers[y]=[t[m] for m in w]
    print('candidate rows before audit',len(answers),flush=True)
    if set(answers)!=set(corner_tree()): return
    data=gzip.compress(('FTO1 '+solved[24:].hex()+'\n'+
        ''.join(fmt(answers[r])+'\n' for r in sorted(answers))).encode(),mtime=0)
    print(verify(-1,data),flush=True)
    with (root/'solved.txt.gz').open('xb') as f: f.write(data)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('helper',type=Path)
    p.add_argument('scratch',type=Path)
    p.add_argument('--ms',type=int,default=200)
    a=p.parse_args()
    require(a.ms>0,'positive limit')
    run(a.helper,a.scratch,a.ms)
