"""Verify the retained s14/label23 frontier and tighten the conditional count.

The ordered bulk replay is external. This check recalculates the corner
multiplicity after putting every remaining centre pattern back in its
physical frame. No sampling is involved.
"""
from collections import Counter
import gzip
from hashlib import sha256
import json
import struct

from long31_batch import DATA, check_front, check_audit, check_gpu, check_replay, check_stages, require


def remaining(data,labels):
    s,j = 14,23
    counts = {j:data[1][s,j][0]}
    front,scalar,hist,device,report,replay,*hashes=(DATA/'long31-cell.log').read_text().splitlines()
    check_front(front,s,counts)
    check_audit([scalar,hist],s,counts)
    n=counts[j]
    require(device.startswith(f'resident jobs 1 input {n} queue_bytes {8*n} '),'device allocation')
    left,hits=check_gpu(report,s,n)
    check_replay(replay,n,left)
    expected={name:h for h,name in (line.split() for line in hashes)}
    require(len(hashes)==3 and set(expected)=={'whole.brf','whole.brf.bin','whole.brf.end'},
            'missing cell hashes')
    raw=gzip.decompress((DATA/'long31-cell.end.gz').read_bytes())
    require(sha256(raw).hexdigest()==expected['whole.brf.end'],'unexpected survivor digest')
    require(struct.unpack_from('<6I',raw)==(0x31465242,s,0,369600,22,left),'survivor header')
    pull=gzip.decompress((DATA/'long31-centres.bin.gz').read_bytes())
    require(sha256(pull).hexdigest()+'  centres.bin' in
            (DATA/'long31-inputs.sha256').read_text().splitlines(),'unexpected map')
    require(len(pull)==12*11520,'centre map size')
    for i in range(0,len(pull),12):
        require(sorted(pull[i:i+12])==list(range(12)),'invalid centre permutation')
    # Keep the edge offset and the raw centre colours as a physical
    # base. Rank numbers for the centres are unnecessary here.
    corner_counts=Counter()
    seen=set()
    groups=set()
    offset=24
    for e,label in enumerate(labels[s]):
        q,num=struct.unpack_from('<II',raw,offset)
        require(q<37260 and q not in groups and (label==j or num==0),'incorrect group')
        groups.add(q)
        offset+=8
        for b,c in struct.iter_unpack('<II',memoryview(raw)[offset:offset+8*num]):
            require(c<11520 and b<1<<24,'invalid coordinates')
            key=(e,b,c)
            require(key not in seen,'duplicate entry')
            seen.add(key)
            raw_b=0
            for i,k in enumerate(pull[c*12:c*12+12]):
                raw_b |= (b>>(2*k)&3)<<(2*i)
            corner_counts[e,raw_b]+=1
        offset+=8*num
    require(offset==len(raw) and len(seen)==left and len(groups)==81,'survivor size')
    freq=Counter(corner_counts.values())
    freq[0]=labels[s].count(j)*369600-len(corner_counts)
    require(min(freq.values())>=0 and max(freq)<=11520,'frame count')
    layers=check_stages((DATA/'long31-stages.log').read_text().splitlines(),counts,hits)
    require(layers[0]==data[2][s,j] and layers[-1]==freq,'unmatched stage endpoints')
    require([max(h) for h in layers]==[252,252,95,54,27,15,9,6],'unexpected peaks')
    _,short,early,match,*ids=(DATA/'long31-early.log').read_text().splitlines()
    rest,first=check_gpu(short,s,n,2)
    require(first==hits[:3] and match==f'depth 2 matched {n} routes and {rest} survivors',
            'early replay differs')
    lengths=check_replay(early,n,rest)
    hashes={name:h for h,name in (line.split() for line in ids)}
    require(len(hashes)==4 and all(hashes[k]==expected[k] for k in ('whole.brf','whole.brf.bin')),
            'different reference traces')
    rerun=json.loads((DATA/'long31-rerun.json').read_text())
    run,=rerun['runs']
    require(run['shape']==s and run['labels']=={str(j):n} and run['rows']==n and
            run['hits']==first and run['lengths']==lengths and run['remaining']==rest and
            run['peak_corners']==[max(h) for h in layers[:3]] and
            (rerun['rows'],rerun['verified'],rerun['remaining'])==(n,n-rest,rest),
            'repeat run disagrees')
    require(run['sha256']=={'s14.brf':hashes['whole.brf'],
                            's14.brf.end':hashes['short.brf.end'],
                            's14.brf.bin':hashes['short.brf.bin']},'repeat files differ')
    print('peaks after detours',*[max(h) for h in layers])
    print('shape',s,'label',j,'normalized',n,'verified',sum(hits),'open',left,
          'positive bases',len(corner_counts),'peak',max(freq))
    print('remaining histogram',' '.join(f'{k}={v}' for k,v in sorted(freq.items())))
    return (s,j),freq


def refine(data):
    from long31_pilot import labels
    from corner_tail import excess
    slots,tails,hist,peak=data
    key,freq=remaining(data,labels(DATA))
    new=excess(freq)[:peak+1]
    require(max(freq)<=peak and all(a<=b for a,b in zip(new,tails[key])),'increased excess')
    return slots,{**tails,key:new},{**hist,key:freq},peak
