"""Race a bounded CPU search against the final corner orbits of a target family.

Only replayable positive words cross the boundary. A timeout, a stale reply
or a failed helper cannot skip an opening or certify an exclusion.
"""
from contextlib import contextmanager
from functools import lru_cache
import os
import subprocess
import sys
from time import monotonic

from audit_rows import extra_rows,physical_maps,physical_play
from model import (close_corners,corner_tree,frames,play,require,solved,
                   step,witness)
from positive import convert,stickers32
from run import parse,read,write

NAMES=('ahead.json','assist.json')


@lru_cache(1)
def universe():
    return frozenset(c.hex() for c in corner_tree())


def position(base,key):
    """Recover all stickers from a legal word, then fix the front corner."""
    moves=parse(base)
    c=bytes.fromhex(key)
    s=physical_play(stickers32.SOLVED,witness(moves,c),physical_maps())
    require(convert.project(s)==c+play(solved,moves)[24:],'wrong CPU start')
    for r in stickers32.frames():
        raw=step(s,r)
        if convert.project(raw)[:4]==solved[:4]:
            return ''.join(map(str,raw))
    raise ValueError('no CPU frame')


def checked(base,key,raw,word):
    require(isinstance(raw,str) and len(raw)==72 and set(raw)<=set('01234567')
            and isinstance(word,str) and word and word==' '.join(word.split())
            and 1<=len(word.split())<=23,'invalid CPU solution')
    body=play(solved,parse(base))[24:]
    rows=dict(extra_rows([raw+'\t'+word],body))
    require(key in rows and play(bytes.fromhex(key)+body,rows[key]) in frames,
            'CPU corner mismatch')
    return rows


def bundle(family,base,solutions):
    return dict(version=1,family=family,base=base,solutions=solutions)


def unpack(obj,family,base):
    require(type(obj)==dict and set(obj)=={'version','family','base','solutions'}
            and type(obj['version'])==int and obj['version']==1
            and type(obj['family'])==int and obj['family']==family and obj['base']==base
            and type(obj['solutions'])==dict and 0<len(obj['solutions'])<=11520,
            'wrong CPU bundle')
    for key,pair in obj['solutions'].items():
        require(isinstance(pair,list) and len(pair)==2,'CPU word pair')
        yield checked(base,key,*pair),pair


def supplied(folder,family,base):
    """Check both the archive checksum and every word, including on restart."""
    for name in NAMES:
        path=folder/name
        if path.exists():
            require(not path.is_symlink(),'linked CPU bundle')
            yield from unpack(read(path),family,base)


@contextmanager
def helper(binary,tables,threads,ms):
    require(threads>0 and ms>0,'CPU limits')
    if tables is not None:
        require(all((tables/name).is_file() for name in
                ('ae-sym288-chiral.prun','cb-sym24.prun')),'CPU tables')
    source=tables.resolve() if tables is not None else '--in-memory'
    try:
        child=subprocess.Popen([binary.resolve(),source,str(threads),str(ms)],
                               stdin=subprocess.PIPE,stdout=subprocess.PIPE,bufsize=0)
    except OSError as exc:
        if tables is not None: raise
        print('cpu-disabled CPU assistance disabled',exc,file=sys.stderr,flush=True)
        yield None
        return
    with child as proc:
        try:
            yield proc
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()


class Race:
    """At most one outstanding request. Never wait for it on the GPU path."""
    def __init__(self,proc,ms,limit):
        require(1<=limit<=11520 and ms>0,'CPU race limits')
        self.proc,self.ms,self.limit=proc,ms,limit
        self.pending=None
        self.cancelling=False
        self.disabled=False
        self.buffer=b''
        self.ready=False
        self.started=monotonic()
        os.set_blocking(proc.stdout.fileno(),False)

    def begin(self,family,base):
        self.family,self.base=family,base
        self.tried,self.found,self.solutions=set(),set(),{}
        # A previous request may still be running. Its answer stays tagged
        # with the old family and is drained before issuing a new one.

    def _receive(self,covered):
        if self.proc.poll() is not None:
            raise RuntimeError('CPU helper exited')
        if self.pending and monotonic()>self.pending[-1]:
            raise TimeoutError('CPU helper exceeded its grace period')
        block=self.proc.stdout.read(4096)
        if block is None: return
        require(block and len(self.buffer)+len(block)<=4096,'CPU protocol')
        self.buffer+=block
        while b'\n' in self.buffer:
            data,self.buffer=self.buffer.split(b'\n',1)
            if not self.ready:
                require(data==b'ready','CPU handshake')
                self.ready=True
                print('cpu-ready',round(monotonic()-self.started,3),flush=True)
                continue
            require(self.pending is not None,'unexpected CPU result')
            family,key,raw,_=self.pending
            self.pending=None
            self.cancelling=False
            start,word=data.decode('ascii').split('\t')
            require(start==raw,'CPU response to wrong request')
            if family!=self.family or key in covered or not word: continue
            rows=checked(self.base,key,raw,word)
            self.solutions[key]=[raw,word]
            self.found.update(close_corners(self.base,rows))

    def update(self,covered,folder,*,final=False):
        if self.disabled: return False
        try:
            self._receive(covered)
            # Table generation overlaps GPU startup. Do not issue work or
            # charge the per-position timeout until the helper is ready.
            if not self.ready: return False
            if self.pending and not self.cancelling:
                family,key,_,_=self.pending
                if family!=self.family or key in covered:
                    require(self.proc.stdin.write(b'cancel\n')==7,'short CPU cancellation')
                    self.cancelling=True
            if len(covered)==11520: return False
            if 11520-len(covered)>self.limit: return False
            left=universe().difference(covered,self.found)
            if left and not final and not self.pending:
                choices=left-self.tried
                if choices:
                    # Prefer the smallest (often singleton) unresolved orbit.
                    orbits=[]
                    while choices:
                        key=min(choices)
                        group=close_corners(self.base,{key})
                        orbits.append((len(group),key,group))
                        choices-=group
                    _,key,group=min(orbits)
                    raw=position(self.base,key)
                    self.tried.update(group)
                    require(self.proc.stdin.write((raw+'\n').encode('ascii'))==73,
                            'short CPU request')
                    self.pending=(self.family,key,raw,monotonic()+self.ms/1000+30)
                    print('cpu-attempt',self.family,len(covered),flush=True)
            if not self.solutions or (left and not final): return False
        except (OSError,RuntimeError,ValueError,KeyError,IndexError) as e:
            print('cpu-disabled CPU assistance disabled',e,file=sys.stderr,flush=True)
            self.disabled=True
            return False
        # Commit once before reporting coverage. On exhaustion keep any
        # verified positives so they cannot be reported as unresolved.
        # An existing assist file is immutable across resumed searches.
        if not self.found.difference(covered): return False
        write(folder/'assist.json',bundle(self.family,self.base,self.solutions))
        covered.update(self.found)
        return len(covered)==11520
