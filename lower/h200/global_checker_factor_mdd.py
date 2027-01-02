"""Exact symbolic reachability on four invariant physical site blocks.

The reduced trie shares identical suffix relations. Moves act independently
on the corner, edge, and two centre blocks; no independence of reachable
states is assumed. Union preserves correlations between blocks.
"""
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from time import perf_counter
import argparse
import json

from global_checker_guard_slice_seeds import S
from model import frames, moves, step

BLOCKS = (tuple(range(24)), tuple(range(24,36)), tuple(S[0]), tuple(S[1]))


class Limit(Exception):
    pass


class Diagram:
    def __init__(self, blocks, max_arcs, max_ops, seconds):
        assert sorted(i for b in blocks for i in b)==list(range(60))
        self.blocks=blocks
        self.pulls=[]
        for m in moves:
            row=[]
            for b in blocks:
                assert {m[i] for i in b}==set(b)
                row.append(tuple(b.index(m[i]) for i in b))
            self.pulls.append(row)
        self.nodes=[(4,()),(4,())]  # false, true
        self.unique={}
        self.arcs=0
        self.peak_arcs=0
        self.ops=0
        self.max_arcs=max_arcs
        self.max_ops=max_ops
        self.deadline=perf_counter()+seconds
        @lru_cache(maxsize=200000)
        def transform(level,value,m):
            return bytes(value[j] for j in self.pulls[m][level])
        self.transform=transform

    def tick(self, n=1):
        self.ops+=n
        if self.ops>self.max_ops: raise Limit('operation budget')
        if self.ops % 4096 < n and perf_counter()>self.deadline:
            raise Limit('time budget')

    def node(self,level,items):
        items=tuple(items)
        if not items:return 0
        key=(level,items)
        v=self.unique.get(key)
        if v is not None:return v
        if self.arcs+len(items)>self.max_arcs: raise Limit('allocated arc budget')
        v=len(self.nodes)
        self.nodes.append(key)
        self.unique[key]=v
        self.arcs+=len(items)
        self.peak_arcs=max(self.peak_arcs,self.arcs)
        return v

    def singleton(self,s):
        x=1
        for level in range(3,-1,-1):
            x=self.node(level,[(bytes(s[i] for i in self.blocks[level]),x)])
        return x

    def union(self,a,b):
        @lru_cache(maxsize=100000)
        def rec(x,y):
            self.tick()
            if x==y or y==0:return x
            if x==0:return y
            if x>y:return rec(y,x)
            lx,ex=self.nodes[x];ly,ey=self.nodes[y]
            assert lx==ly and lx<4
            dx=dict(ex)
            for v,c in ey:
                dx[v]=rec(dx.get(v,0),c)
            self.tick(len(dx))
            return self.node(lx,sorted(dx.items()))
        return rec(a,b)

    def image(self,root,m):
        @lru_cache(maxsize=100000)
        def rec(x):
            self.tick()
            if x<2:return x
            lev,edges=self.nodes[x]
            self.tick(len(edges))
            out=sorted((self.transform(lev,v,m),rec(c)) for v,c in edges)
            return self.node(lev,out)
        return rec(root)

    def collect(self,roots):
        old=self.nodes
        fresh=[(4,()),(4,())]
        unique={}
        remap={0:0,1:1}
        arcs=0
        def visit(x):
            nonlocal arcs
            if x in remap:return remap[x]
            lev,edges=old[x]
            self.tick(1+len(edges))
            key=(lev,tuple((v,visit(c)) for v,c in edges))
            y=unique.get(key)
            if y is None:
                y=len(fresh);fresh.append(key);unique[key]=y;arcs+=len(edges)
            remap[x]=y
            return y
        out=[visit(x) for x in roots]
        self.nodes,self.unique,self.arcs=fresh,unique,arcs
        return out

    def count(self,root):
        @lru_cache(None)
        def rec(x):
            if x<2:return x
            return sum(rec(c) for _,c in self.nodes[x][1])
        return rec(root)

    def contains(self,root,s):
        for lev,b in enumerate(self.blocks):
            if root<2:return False
            l,edges=self.nodes[root]
            assert l==lev
            root=dict(edges).get(bytes(s[i] for i in b),0)
        return root==1


def run(depth,arcs,ops,seconds,order):
    start=perf_counter()
    mgr=Diagram([BLOCKS[i] for i in order],arcs,ops,seconds)
    ball=0
    for g in frames:ball=mgr.union(ball,mgr.singleton(g))
    ball,=mgr.collect([ball])
    literal=set(frames)
    layers=[dict(depth=0,states=mgr.count(ball),nodes=len(mgr.nodes)-2,arcs=mgr.arcs)]
    stopped=None
    for d in range(1,depth+1):
        try:
            nxt=ball
            for m in range(16):
                nxt=mgr.union(nxt,mgr.image(ball,m))
                ball,nxt=mgr.collect([ball,nxt])
            n=mgr.count(nxt)
            if d<=3:
                literal |= {step(s,m) for s in literal for m in moves}
                assert n==len(literal) and all(mgr.contains(nxt,s) for s in literal)
            assert n>=layers[-1]['states']
            ball,=mgr.collect([nxt])
            layers.append(dict(depth=d,states=n,nodes=len(mgr.nodes)-2,arcs=mgr.arcs))
        except Limit as e:
            stopped=str(e)
            break
    return dict(scope='Exact union of visible states from all goals through completed depths. '
                'No inference about unfinished layers or full coverage.',
                order=order,limits=dict(depth=depth,arcs=arcs,ops=ops,seconds=seconds),
                completed_layers=layers,stopped=stopped,peak_allocated_arcs=mgr.peak_arcs,
                operations=mgr.ops,seconds=round(perf_counter()-start,3),
                literal_check_through=min(3,layers[-1]['depth']))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--depth',type=int,default=23)
    p.add_argument('--arcs',type=int,default=500000)
    p.add_argument('--ops',type=int,default=10000000)
    p.add_argument('--seconds',type=float,default=20)
    p.add_argument('--order',default='2301')
    p.add_argument('--output',type=Path)
    a=p.parse_args()
    order=tuple(map(int,a.order))
    assert sorted(order)==list(range(4)) and 0<=a.depth<=23
    assert 1000<=a.arcs<=2000000 and 1000<=a.ops<=20000000 and 0<a.seconds<=30
    r=run(a.depth,a.arcs,a.ops,a.seconds,order)
    text=json.dumps(r,indent=2)+'\n'
    if a.output:
        with a.output.open('x') as f:f.write(text)
    print(text,end='')


if __name__=='__main__':main()
