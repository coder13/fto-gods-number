"""Verify an early cutoff reproduces the corresponding portion of a deeper trace."""
from pathlib import Path
import struct
import sys

import numpy as np

from long31_batch import require, digest


def verify(src,full,short,end,d):
    require(1<=d<=7, 'depth')
    word=np.dtype('<u8')
    complete=np.memmap(full,dtype=word,mode='r')
    early=np.memmap(short,dtype=word,mode='r')
    with src.open('rb') as f, end.open('rb') as out:
        *head,n=struct.unpack('<6I',f.read(24))
        *again,pending=struct.unpack('<6I',out.read(24))
        require(head==again and head[0]==0x31465242 and head[4]==22,'frontier header')
        require(len(early)==len(complete)==n,'trace lengths')
        index=remaining=0
        for _ in range(81):
            q,count=struct.unpack('<2I',f.read(8))
            r,size=struct.unpack('<2I',out.read(8))
            require(q==r,'group')
            left=0
            for start in range(0,count,1<<18):
                k=min(count-start,1<<18)
                data=np.frombuffer(f.read(k*8),dtype=word)
                require(len(data)==k,'input truncated')
                orig=complete[index:index+k]
                keep=((orig>>44)&15)>d
                predicted=orig.copy()
                predicted[keep]=np.iinfo(word).max
                require(np.array_equal(predicted,early[index:index+k]),'trace mismatch')
                exp=data[keep]
                require(exp.tobytes()==out.read(8*len(exp)),'different remaining rows')
                left+=len(exp)
                index+=k
            require(left==size,'survivor count')
            remaining+=left
        require(index==n and remaining==pending and not f.read(1) and not out.read(1),
                'input or survivor size')
    print('depth',d,'matched',n,'routes and',pending,'survivors')
    for f in [src,full,short,end]:
        print(digest(f),f.name)


if __name__=='__main__':
    verify(*map(Path,sys.argv[1:5]),int(sys.argv[5]))
