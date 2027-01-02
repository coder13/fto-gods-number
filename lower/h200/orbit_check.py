"""Run Lean against a complete orbit_multi feed. Check every claimed type.

Each group is checked in a fresh Lean process. We add an independent
statement using the actual 36 body bytes in the feed, without referring
to a generated base or trusting a module title. No partial output is
accepted as a certificate of the complete set.
"""
import argparse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time

from model import solved, require
from orbit_plan_count import count

ROOT=Path(__file__).resolve().parents[2]
LIB=ROOT/'lean/.lake/build/lib/lean'


def sha(b):
    return hashlib.sha256(b).hexdigest()


def tsv(path):
    with path.open(newline='') as file:
        return list(csv.DictReader(file,delimiter='\t'))


def inputs(feed, directory):
    plans=count()
    rows=tsv(feed)
    index=tsv(directory/'index.tsv')
    groups=defaultdict(list)
    specs=set()
    require(len(rows)==len(index)==plans['families']==1448,'need all 1448 families')
    for i,(row,entry) in enumerate(zip(rows,index,strict=True)):
        require(row['id']==entry['id']==str(i) and row['body']==entry['body'],'wrong family')
        require(sha((feed.parent/row['path']).read_bytes())==entry['sha256'],'wrong ledger')
        require(entry['theorem']==f'OrbitFeed.B{i:04d}.covered','unexpected theorem name')
        require(len(bytes.fromhex(row['body']))==36,'body length')
        require(re.fullmatch(r'OrbitFeed\.Plan[0-9]+',entry['plan']) and
                re.fullmatch(r'OrbitFeed\.Group[0-9]+',entry['module']),'module name')
        specs.add(entry['plan'])
        groups[entry['module']].append(entry)
    modules=(directory/'modules.txt').read_text().splitlines()
    require(len({row['body'] for row in rows})==len(rows),'repeated body')
    require(set(modules)==(set(groups)|specs) and len(modules)==len(set(modules)),'module list')
    require(len(specs)==plans['action_sets']==23,'plan count')
    require(sum(int(e['representatives']) for e in index)==plans['representative_words'],'lane count')
    return sorted(specs),dict(groups)


def assertions(entries):
    lines=['','open Fto']
    for e in entries:
        packed=int.from_bytes(solved[:24]+bytes.fromhex(e['body']),'little')
        lines.append(f"example {{s : State}} (hs : legal s) (hb : Fibre.sameBase s (readSite 0x{packed:x})) : "
                     f"within s 23 := {e['theorem']} hs hb")
    return ('\n'.join(lines)+'\n').encode()


def run(feed,directory,jobs,until):
    plans,groups=inputs(feed,directory)
    archive=directory/'checked.json'
    require(not archive.exists(),'use a fresh output directory')
    start=time.monotonic()
    env=dict(os.environ,LEAN_PATH=str(directory)+os.pathsep+str(LIB),LEAN_NUM_THREADS='1')
    require((LIB/'Fto/Lower/OrbitMulti.olean').exists(),'build Fto.Lower.OrbitMulti first')
    def check(name):
        base=Path(name.replace('.','/'))
        source=(directory/base.with_suffix('.lean')).read_bytes()
        entries=groups.get(name,[])
        if entries:
            require(source.splitlines()[0]==('import '+entries[0]['plan']).encode(),'wrong plan')
            require(all(e['plan']==entries[0]['plan'] for e in entries),'multiple plans in one group')
            cmd=['lean','-j1','--stdin']
            data=source+assertions(entries)
        else:
            cmd=['lean','-j1','-o',str(base.with_suffix('.olean')),str(base.with_suffix('.lean'))]
            data=None
        timeout=None
        if until:
            timeout=until-time.time()
            require(timeout>0,'check deadline reached')
        proc=subprocess.run(cmd,cwd=directory,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                            input=data,timeout=timeout)
        report=proc.stdout.decode()
        (directory/base.with_suffix('.log')).write_text(report)
        require(proc.returncode==0 and 'sorry' not in report and 'error:' not in report,
                name+' failed: '+report[-700:])
        for e in entries:
            line=f"'{e['theorem']}' depends on axioms: [propext, Classical.choice, Quot.sound]"
            require(report.splitlines().count(line)==1,'axiom audit '+name+' '+e['theorem'])
        return {'module':name,'source':sha(source),'families':len(entries),
                'assertions':sha(assertions(entries)) if entries else None,
                'words':sum(int(e['representatives']) for e in entries)}
    results=[]
    total=0
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        for stage in [plans,sorted(groups)]:
            futures=[pool.submit(check,name) for name in stage]
            try:
                for f in as_completed(futures):
                    item=f.result()
                    total+=item['families']
                    results.append(item)
                    print(item['module'],total,'families',len(results),'modules',
                          round(time.monotonic()-start,2),'seconds',flush=True)
            except BaseException:
                for future in futures:future.cancel()
                raise
    require(total==1448 and len(results)==len(groups)+len(plans),'incomplete')
    final={'families':total,'plans':len(plans),'groups':len(groups),
           'representatives':sum(e['words'] for e in results),
           'feed_sha256':sha(feed.read_bytes()),'index_sha256':sha((directory/'index.tsv').read_bytes()),
           'modules':sorted(results,key=lambda r:r['module'])}
    with archive.open('x') as out:print(json.dumps(final,indent=2),file=out)
    print('Lean checked',total,'body theorems with',final['representatives'],'representative solutions')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('feed',type=Path)
    p.add_argument('directory',type=Path)
    p.add_argument('-j','--jobs',type=int,default=2,choices=range(1,9))
    p.add_argument('--until',type=int,help='stop by this Unix timestamp')
    a=p.parse_args()
    run(a.feed.resolve(),a.directory.resolve(),a.jobs,a.until)
