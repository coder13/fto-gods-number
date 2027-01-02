"""Local subprocess tests. Never contacts a provider or requests cleanup."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from runpod_delta_pull import copy


class SnapshotTest(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)/'remote'
        self.dest=Path(temp.name)/'local'
        self.jobs=list(range(31,95))
        self.root.mkdir()
        (self.root/'families.txt').write_text(' '.join(map(str,self.jobs)))
        (self.root/'search.log').write_text('start x\n{"hits":2}\nprogress y\n')
        self.paths=['data/search/axis31.22/plan.json','data/search/axis94.23/0000007.json']
        for path in self.paths:
            (self.root/path).parent.mkdir(parents=True)
            (self.root/path).write_text(path)
        self.calls=[]
        self.split=self.drop=False

    def call(self,tool,args):
        self.calls.append(tool)
        if tool=='get-pod':
            return dict(id='test',name='fto-trial-12345678')
        self.assertEqual(tool,'exec-pod')
        cmd=args['body']['command']
        cmd[3]=cmd[3].replace('/tmp/fto-trial',str(self.root))
        if cmd[4]=='fetch':
            if self.split and len(json.loads(cmd[5]))>1:
                return dict(truncated=True)
            if self.drop: cmd[5]='[]'
        result=subprocess.run(cmd,check=True,capture_output=True,text=True)
        return dict(exitCode=0,timedOut=False,truncated=False,stdout=result.stdout)

    def poll(self,name='fto-trial-12345678'):
        self.calls=[]
        return copy(self.call,'test',name,self.dest,self.jobs)

    def test_partial_retry_final(self):
        self.split=True
        self.assertEqual(self.poll()[1:],(2,False))
        self.assertEqual(len(self.calls),5)
        self.assertEqual((self.dest/'search.log').read_text(),'start x\nprogress y\n')
        self.assertEqual(self.poll()[1:],(0,False))
        self.assertEqual(len(self.calls),2)
        (self.root/'exitcode').write_text('2\n')
        self.assertEqual(self.poll()[1:],(0,True))
        (self.dest/self.paths[0]).write_text('corrupt')
        with self.assertRaisesRegex(ValueError,'snapshot mismatch'): self.poll()

    def test_immutable_cpu_witnesses_beside_shards(self):
        folder=self.root/'data/search/axis94.23'
        for name in ('ahead.json','assist.json','noise.json'):
            (folder/name).write_text(name)
        self.assertEqual(self.poll()[1:],(4,False))
        copied=self.dest/'data/search/axis94.23'
        for name in ('ahead.json','assist.json'):
            self.assertEqual((copied/name).read_text(),name)
        self.assertFalse((copied/'noise.json').exists())
        (self.root/'exitcode').write_text('0')
        (copied/'assist.json').write_text('bad')
        with self.assertRaisesRegex(ValueError,'snapshot mismatch'):
            self.poll()

    def test_fail_closed(self):
        with self.assertRaisesRegex(ValueError,'identity'): self.poll('fto-trial-87654321')
        self.jobs.reverse()
        with self.assertRaisesRegex(ValueError,'manifest'): self.poll()
        self.jobs.reverse()
        self.drop=True
        with self.assertRaisesRegex(ValueError,'incomplete'): self.poll()
        self.assertFalse(self.dest.exists())
        self.drop=False
        p=self.root/'data/search/axis987.22/plan.json'
        p.parent.mkdir()
        p.write_text('x')
        with self.assertRaisesRegex(ValueError,'unexpected'): self.poll()


    def test_split_index_on_timeout_and_late_exit(self):
        indexes=[]
        def call(tool,args):
            if tool=='exec-pod' and args['body']['command'][4]=='index':
                indexes.append(json.loads(args['body']['command'][5]))
                if len(indexes)==1:
                    return dict(truncated=False,timedOut=True)
                if len(indexes)==3: (self.root/'exitcode').write_text('0')
            return self.call(tool,args)
        result=copy(call,'test','fto-trial-12345678',self.dest,self.jobs)
        self.assertEqual(result[1:],(2,False))
        self.assertEqual(sum(result[0].values()),2)
        self.assertEqual(indexes,[self.jobs,self.jobs[:32],self.jobs[32:]])
        self.assertEqual(self.calls.count('get-pod'),1)
        self.assertFalse((self.dest/'exitcode').exists())
        self.assertEqual(self.poll()[1:],(0,True))
        self.assertEqual((self.dest/'exitcode').read_text(),'0')

    def test_bounded_final_digest(self):
        import base64,zlib
        # Prepopulate both sides to exercise a final pass without any
        # fetches. All 2049 shards are in one family.
        folder=Path('data/search/axis31.22')
        (self.dest/folder).mkdir(parents=True)
        for i in range(2049):
            f=folder/f'{i:07}.json'
            (self.root/f).write_text(str(i))
            (self.dest/f).hardlink_to(self.root/f)
        (self.root/'exitcode').write_text('0')
        sizes=[]
        def call(tool,args):
            if tool=='exec-pod':
                cmd=args['body']['command']
                self.assertLessEqual(max(map(len,cmd)),4096)
                if cmd[4]=='digest':
                    raw=zlib.decompress(base64.b64decode(''.join(cmd[5:])))
                    sizes.append(len(json.loads(raw)))
                    if len(sizes)==1: raise TimeoutError()
            return self.call(tool,args)
        result=copy(call,'test','fto-trial-12345678',self.dest,self.jobs)
        self.assertEqual(result[1:],(2,True))
        self.assertEqual(sizes,[2048,1024,1024,3])
        (self.dest/self.paths[1]).write_text('damaged')
        with self.assertRaisesRegex(ValueError,'snapshot mismatch'): self.poll()


if __name__=='__main__':
    unittest.main()
