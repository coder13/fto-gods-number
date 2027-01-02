"""Content-checked local cache for deterministic repeated-edge source lists."""
import fcntl, hashlib, json, os, platform, shlex, shutil, subprocess, tempfile
from pathlib import Path
from producer import BY_ID, HERE, SRC, sha

ROOT=HERE.parent
DATA=SRC

class Generator:
    """Build the isolated deterministic generator without changing shared sources."""
    def __init__(self, directory, mapped=False, snapshot=None):
        self.directory=Path(directory)
        self.directory.mkdir(parents=True,exist_ok=True)
        for name in ('family_wave_many.cpp','six_lifted_shell.cpp'):
            shutil.copyfile(ROOT/name,self.directory/name)
        p=self.directory/'six_lifted_shell.cpp'
        old='sort(tmp.begin(),tmp.end(),lessKey);'
        s=p.read_text()
        if s.count(old)!=1:raise ValueError('generator tie-break location changed')
        p.write_text(s.replace(old,'''sort(tmp.begin(),tmp.end(),[](const Lift& a,const Lift& b){
                if(lessKey(a,b))return true;
                if(lessKey(b,a))return false;
                return a.word<b.word;
            });'''))
        self.snapshot=Path(snapshot) if snapshot is not None else None
        if self.snapshot is not None and not mapped:
            raise ValueError('snapshot requires mapped generation')
        src=self.directory/'source_stream.cpp'
        source=('source_frontier_compact.cpp' if self.snapshot is not None else
                'source_stream_mapped.cpp' if mapped else 'source_stream.cpp')
        shutil.copyfile(HERE/source,src)
        if mapped:shutil.copyfile(HERE/'token_map.hpp',self.directory/'token_map.hpp')
        flags=['-O3','-std=c++17','-pthread','-I',str(ROOT)]
        compiler=subprocess.check_output(['c++','--version'])
        dep=subprocess.check_output(['c++',*flags,'-MM',str(src)],text=True)
        names=shlex.split(dep.replace('\\\n',' '))[1:]
        digest=hashlib.sha256(compiler+platform.platform().encode())
        for name in sorted(names,key=lambda x:Path(x).name):
            path=Path(name)
            digest.update(path.name.encode()+b'\0'+bytes.fromhex(sha(path)))
        self.model=DATA/'model';self.control=DATA/'control'
        for path in (self.model,self.control):
            digest.update(bytes.fromhex(sha(path)))
        self.fingerprint=digest.hexdigest()
        self.exe=self.directory/'stream'
        subprocess.run(['c++',*flags,str(src),'-o',str(self.exe)],check=True)
        self.proc=None;self.log=None

    def warm(self):
        if self.proc is not None:return
        args=[self.exe,self.model,self.control,str(self.prefix)]
        if self.snapshot is not None:
            meta=json.loads(self.snapshot.with_suffix(self.snapshot.suffix+'.json').read_text())
            if meta['fingerprint']!=self.fingerprint or sha(self.snapshot)!=meta['sha256']:
                raise ValueError('frontier snapshot fingerprint or digest mismatch')
            args.extend(['load',str(self.snapshot)])
        self.log=(self.directory/'generator.log').open('w')
        self.proc=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                                   stderr=self.log,text=True)
        if self.proc.stdout.readline().strip()!='READY':
            self.close()
            raise RuntimeError('generator startup')

    def create_snapshot(self):
        """Explicitly build a local snapshot. Never replace an existing snapshot."""
        if self.snapshot is None:
            raise ValueError('snapshot path required')
        path=self.snapshot
        meta=path.with_suffix(path.suffix+'.json')
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.with_suffix(path.suffix+'.lock').open('a+b') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            if path.exists() or meta.exists():
                raise ValueError('snapshot or metadata already exists')
            with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
                temp=Path(tmp)/'frontier'
                result=subprocess.run([self.exe,self.model,self.control,str(Path(tmp)/'g'),
                                       'make',str(temp)],stdin=subprocess.DEVNULL,
                                      stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                                      check=True)
                if result.stdout.strip()!=b'READY':
                    raise RuntimeError('snapshot builder did not complete')
                info=dict(fingerprint=self.fingerprint,sha256=sha(temp),size=temp.stat().st_size)
                tempmeta=Path(tmp)/'meta'
                tempmeta.write_text(json.dumps(info,indent=2)+'\n')
                os.replace(temp,path)
                os.replace(tempmeta,meta)
        return info

    def start(self,prefix):
        if self.proc is not None:raise ValueError('already started')
        self.prefix=Path(prefix)

    def request(self,ids):
        ids=list(ids)
        if not ids or any(i not in BY_ID for i in ids):raise ValueError('source ids')
        self.warm()
        self.proc.stdin.write(' '.join(map(str,ids))+'\n');self.proc.stdin.flush()
        if self.proc.stdout.readline().strip()!=f'DONE {len(ids)}':
            raise RuntimeError('generator request')
        return [Path(str(self.prefix)+str(i)+'.right') for i in ids]

    def close(self):
        if self.proc is not None:
            self.proc.stdin.close()
            try:self.proc.wait(timeout=30)
            except subprocess.TimeoutExpired:self.proc.kill();self.proc.wait()
            self.proc.stdout.close();self.proc=None
        if self.log:self.log.close();self.log=None

class SourceCache:
    """Cache generated files under a compiler/source/model fingerprint.

    The cache is local and exclusively managed by this class. A lock serializes
    publication. Existing files are hashed on first use per process.
    """
    def __init__(self, root, generator, max_bytes=2*1024**3):
        self.root=Path(root)/generator.fingerprint
        self.root.mkdir(parents=True,exist_ok=True)
        self.generator=generator;self.max_bytes=max_bytes
        self.pins=json.loads((HERE/'source-plan-v2.json').read_text())['sha256']
        self.verified={};self.stats=dict(hits=0,misses=0,hashes=0)
        self.tmp=tempfile.TemporaryDirectory(dir=self.root)
        generator.start(Path(self.tmp.name)/'g')

    def get(self,idx):
        if idx not in BY_ID:raise ValueError('unknown source')
        expected=8*BY_ID[idx]['count']
        path=self.root/f'g{idx}.right';meta=self.root/f'g{idx}.json'
        with (self.root/'lock').open('a+b') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            if path.exists() and meta.exists():
                info=json.loads(meta.read_text())
                stat=path.stat()
                sig=(stat.st_size,stat.st_mtime_ns,stat.st_ino)
                if stat.st_size!=expected or info['fingerprint']!=self.generator.fingerprint:
                    raise ValueError('cache size or fingerprint mismatch')
                if str(idx) in self.pins and info['sha256']!=self.pins[str(idx)]:
                    raise ValueError('cache pinned digest mismatch')
                if self.verified.get(idx)!=sig:
                    if sha(path)!=info['sha256']:raise ValueError('cache digest mismatch')
                    self.stats['hashes']+=1;self.verified[idx]=sig
                self.stats['hits']+=1
                return path,info['sha256']
            if path.exists() or meta.exists():raise ValueError('incomplete cache entry')
            used=sum(p.stat().st_size for p in self.root.glob('g*.right'))
            if used+expected>self.max_bytes:raise ValueError('cache capacity exceeded')
            if shutil.disk_usage(self.root).free < expected+1024**3:
                raise ValueError('insufficient disk reserve')
            src=self.generator.request([idx])[0]
            if src.stat().st_size!=expected:raise ValueError('generator size mismatch')
            digest=sha(src);self.stats['hashes']+=1
            if str(idx) in self.pins and digest!=self.pins[str(idx)]:
                raise ValueError('generated pinned digest mismatch')
            os.replace(src,path)
            temp=meta.with_suffix('.tmp')
            temp.write_text(json.dumps(dict(fingerprint=self.generator.fingerprint,
                                            sha256=digest,size=expected))+'\n')
            os.replace(temp,meta)
            stat=path.stat();self.verified[idx]=(stat.st_size,stat.st_mtime_ns,stat.st_ino)
            self.stats['misses']+=1
            return path,digest

    def close(self):
        self.generator.close();self.tmp.cleanup()
