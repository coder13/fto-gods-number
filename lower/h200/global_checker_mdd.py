"""Bounded exact multi-valued decision diagrams for FTO reachable sets.

Variables encode invariant site orbits or per-colour position sets. Moves
act independently on these coordinates. Nodes are canonical and set union is exact. Resource
limits stop the experiment without treating a partial layer as complete.
"""
import argparse
from functools import lru_cache
import json
from time import perf_counter

from family_wave_mixed_incidence_verify import AS, BS
from model import frames, moves, require, solved, step

SITES={'c':tuple(range(24)), 'e':tuple(range(24,36)), 'a':AS, 'b':BS}


class Limit(Exception):
    pass


class Diagram:
    def __init__(self, order, max_nodes, max_arcs):
        self.sites=[SITES[c] for c in order]
        self.perms=[]
        for sites in self.sites:
            require(all({m[i] for i in sites}==set(sites) for m in moves),
                    'invariant coordinate')
            self.perms.append([tuple(sites.index(m[i]) for i in sites) for m in moves])
        # 0 is empty, 1 is the accepting terminal.
        self.nodes=[None,None]
        self.index={}
        self.arcs=0
        self.max_nodes=max_nodes
        self.max_arcs=max_arcs
        self.image_value=lru_cache(maxsize=150000)(self._image_value)
        self.image=lru_cache(maxsize=100000)(self._image)
        self.union=lru_cache(maxsize=100000)(self._union)
        self.size=lru_cache(maxsize=100000)(self._size)

    def _image_value(self,level,value,move):
        return bytes(value[i] for i in self.perms[level][move])

    def encode(self,state):
        return [bytes(state[i] for i in sites) for sites in self.sites]

    def node(self,level,arcs):
        if not arcs:
            return 0
        key=(level,tuple(arcs))
        old=self.index.get(key)
        if old is not None:
            return old
        if len(self.nodes)>=self.max_nodes or self.arcs+len(arcs)>self.max_arcs:
            raise Limit
        n=len(self.nodes)
        self.nodes.append(key)
        self.index[key]=n
        self.arcs+=len(arcs)
        return n

    def singleton(self,state):
        n=1
        values=self.encode(state)
        for level in reversed(range(len(values))):
            n=self.node(level,[(values[level],n)])
        return n

    def _image(self,n,move):
        if n<2:
            return n
        level,arcs=self.nodes[n]
        mapped=sorted((self.image_value(level,v,move),self.image(c,move)) for v,c in arcs)
        return self.node(level,mapped)

    def _union(self,a,b):
        if a==b or b==0:
            return a
        if a==0:
            return b
        require(a>=2 and b>=2,'union levels')
        la,aa=self.nodes[a];lb,bb=self.nodes[b]
        require(la==lb,'union level mismatch')
        i=j=0
        out=[]
        while i<len(aa) and j<len(bb):
            va,ca=aa[i];vb,cb=bb[j]
            if va<vb:
                out.append(aa[i]);i+=1
            elif vb<va:
                out.append(bb[j]);j+=1
            else:
                out.append((va,self.merge(ca,cb)));i+=1;j+=1
        out.extend(aa[i:]);out.extend(bb[j:])
        return self.node(la,out)

    def merge(self,a,b):
        if a>b:
            a,b=b,a
        return self.union(a,b)

    def _size(self,n):
        if n<2:
            return n
        return sum(self.size(c) for _,c in self.nodes[n][1])

    def contains(self,n,state):
        for v in self.encode(state):
            if n<2:
                return False
            n=dict(self.nodes[n][1]).get(v,0)
        return n==1

    def compact(self,roots):
        # Retain only nodes reachable from the live roots. All cached IDs must
        # be discarded before the new numbering is used.
        old=self.nodes
        self.image.cache_clear();self.union.cache_clear();self.size.cache_clear()
        self.nodes=[None,None];self.index={};self.arcs=0
        remap={0:0,1:1}
        def visit(n):
            if n not in remap:
                level,arcs=old[n]
                remap[n]=self.node(level,[(v,visit(c)) for v,c in arcs])
            return remap[n]
        return [visit(n) for n in roots]

    def reachable_nodes(self,root):
        todo=[root];seen=set();arcs=0
        while todo:
            n=todo.pop()
            if n<2 or n in seen:
                continue
            seen.add(n)
            edges=self.nodes[n][1];arcs+=len(edges)
            todo.extend(c for _,c in edges)
        return len(seen),arcs


class PieceDiagram(Diagram):
    """One position subset per colour, omitting each orbit's last colour."""
    def __init__(self,order,max_nodes,max_arcs):
        self.sites=[]
        self.colours=[]
        self.perms=[]
        for orbit in order:
            sites=SITES[orbit]
            require(all({m[i] for i in sites}==set(sites) for m in moves),
                    'invariant coordinate')
            colours=sorted({solved[i] for i in sites})
            for colour in colours[:-1]:
                self.sites.append(sites)
                self.colours.append(colour)
                self.perms.append([tuple(sites.index(m.index(i)) for i in sites)
                                   for m in moves])
        self.nodes=[None,None]
        self.index={}
        self.arcs=0
        self.max_nodes=max_nodes
        self.max_arcs=max_arcs
        self.image_value=lru_cache(maxsize=150000)(self._image_value)
        self.image=lru_cache(maxsize=100000)(self._image)
        self.union=lru_cache(maxsize=100000)(self._union)
        self.size=lru_cache(maxsize=100000)(self._size)

    def _image_value(self,level,value,move):
        p=self.perms[level][move]
        out=0
        while value:
            bit=value & -value
            out |= 1 << p[bit.bit_length()-1]
            value ^= bit
        return out

    def encode(self,state):
        return [sum(1<<j for j,i in enumerate(sites) if state[i]==colour)
                for sites,colour in zip(self.sites,self.colours)]


def explicit(depth,all_frames):
    states=set(frames if all_frames else [solved])
    for _ in range(depth):
        states|={step(s,m) for s in states for m in moves}
    return states


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--order',default='aebc')
    p.add_argument('--encoding',choices=('orbits','pieces'),default='orbits')
    p.add_argument('--control-depth',type=int,default=3)
    p.add_argument('--depth',type=int,default=6)
    p.add_argument('--max-nodes',type=int,default=250000)
    p.add_argument('--max-arcs',type=int,default=3000000)
    p.add_argument('--frames',action='store_true')
    a=p.parse_args()
    require(len(a.order)==4 and set(a.order)==set(SITES),'coordinate order')
    require(0<=a.depth<=23 and a.max_nodes>=10 and a.max_arcs>=100,'limits')
    require(0<=a.control_depth<=4,'control depth')
    t=perf_counter();cls=Diagram if a.encoding=='orbits' else PieceDiagram
    d=cls(a.order,a.max_nodes,a.max_arcs)
    root=0
    for s in frames if a.frames else [solved]:
        root=d.merge(root,d.singleton(s))
    rows=[];stopped=False
    for depth in range(a.depth+1):
        if depth:
            try:
                old=root;new=old
                for m in range(16):
                    if d.arcs> a.max_arcs*0.4 or len(d.nodes)>a.max_nodes*0.4:
                        old,new=d.compact([old,new])
                    new=d.merge(new,d.image(old,m))
                root,=d.compact([new])
            except Limit:
                stopped=True
                break
        size=d.size(root)
        if depth<=a.control_depth:
            states=explicit(depth,a.frames)
            require(size==len(states) and all(d.contains(root,s) for s in states),
                    'explicit reachability control')
        nodes,arcs=d.reachable_nodes(root)
        rows.append(dict(depth=depth,positions=str(size),reachable_nodes=nodes,
                         reachable_arcs=arcs,allocated_nodes=len(d.nodes),
                         allocated_arcs=d.arcs,seconds=round(perf_counter()-t,3)))
        print(json.dumps(rows[-1]),flush=True)
    print(json.dumps(dict(order=a.order,encoding=a.encoding,frames=a.frames,resource_limit=stopped,
                          complete_depth=rows[-1]['depth'],rows=rows)),flush=True)


if __name__=='__main__':
    main()
