"""Test projected edge contact against every B orbit in supplied archives."""
from global_checker_complete3 import group_actions,mul,body,identity,play,edge,btrits
from pathlib import Path
from zipfile import ZipFile
import sys
actions=list(group_actions())
assert len(actions)==576
target=body(False)
images={mul(c,mul(target,p))[24:36] for p,c in actions}
print('target edge images',len(images))
for path in sys.argv[1:]:
    with ZipFile(path) as f:
        count=0;contacts=[];cuts={}
        for name in f.namelist():
            if not name.endswith('/heads.tsv'):continue
            xs=[bytes.fromhex(l.split()[1]) for l in f.read(name).decode().splitlines()]
            group={play(xs[0],btrits(i))[24:36] for i in range(81)}
            assert len(group)==81 and all(x[24:36] in group for x in xs)
            cut=name.split("/")[1].split("-")[0]
            assert cuts.setdefault(cut,group)==group
            count+=1
            if group&images:contacts.append(name)
        print(Path(path).name,count,sorted(cuts),contacts)
