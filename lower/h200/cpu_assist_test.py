"""No GPU or provider access. Exercise helper protocol and evidence boundaries."""
import io
import os
from contextlib import nullcontext,redirect_stderr,redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from cpu_assist import Race,bundle,checked,position,supplied,universe,unpack
from model import close_corners,play,solved
from positive import stickers32
from run import parse,read,write


class AssistanceTest(unittest.TestCase):
    def setUp(self):
        scratch=TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root=Path(scratch.name)
        self.base='0'
        self.key=play(solved,parse(self.base))[:24].hex()
        self.raw=position(self.base,self.key)
        for m in stickers32.moves():
            try:
                checked(self.base,self.key,self.raw,m)
                self.word=m
                break
            except ValueError:
                pass
        self.assertTrue(hasattr(self,'word'))
        self.words={self.key:[self.raw,self.word]}
        self.covered=set(universe())-{self.key}
        r,w=os.pipe()
        self.rx=os.fdopen(r,'rb',buffering=0)
        self.tx=os.fdopen(w,'wb',buffering=0)
        self.addCleanup(self.rx.close)
        self.addCleanup(self.tx.close)
        self.proc=SimpleNamespace(stdout=self.rx,stdin=io.BytesIO(),poll=lambda:None)
        self.race=Race(self.proc,1000,1)
        self.race.begin(31,self.base)

    def tick(self):
        return self.race.update(self.covered,self.root)

    def start(self):
        self.assertFalse(self.tick())
        self.assertEqual(self.proc.stdin.getvalue(),b'')
        self.assertIsNone(self.race.pending)
        self.tx.write(b'rea')
        self.assertFalse(self.tick())
        self.assertIsNone(self.race.pending)
        self.tx.write(b'dy\n')
        self.assertFalse(self.tick())
        self.assertEqual(self.proc.stdin.getvalue(),(self.raw+'\n').encode())
        self.assertFalse(self.tick())
        self.assertEqual(len(self.proc.stdin.getvalue()),73)

    def reply(self,word):
        self.tx.write(f'{self.raw}\t{word}\n'.encode())

    def test_split_reply_and_restart(self):
        self.start()
        self.tx.write(self.raw.encode()+b'\t')
        self.assertFalse(self.tick())
        self.assertFalse((self.root/'assist.json').exists())
        self.tx.write((self.word+'\n').encode())
        self.assertTrue(self.tick())
        self.assertEqual(len(self.covered),11520)
        replay=list(supplied(self.root,31,self.base))
        self.assertEqual(len(replay),1)
        self.assertIn(self.key,replay[0][0])
        self.assertEqual(read(self.root/'assist.json'),bundle(31,self.base,self.words))

    def test_exhaustion_saves_partial_word_without_claiming_closure(self):
        self.start()
        self.reply(self.word)
        self.race.limit=2
        other=next(k for k in self.covered if k not in
                   close_corners(self.base,{self.key}))
        self.covered.remove(other)
        self.assertFalse(self.race.update(self.covered,self.root,final=True))
        self.assertNotIn(other,self.covered)
        self.assertIn(self.key,self.covered)
        self.assertIsNone(self.race.pending)
        self.assertTrue((self.root/'assist.json').exists())

    def test_empty_timeout_once(self):
        self.start()
        self.reply('')
        self.assertFalse(self.tick())
        self.assertFalse(self.tick())
        self.assertEqual(len(self.proc.stdin.getvalue()),73)
        self.assertNotIn(self.key,self.covered)
        self.assertFalse(list(self.root.iterdir()))

    def test_gpu_wins_then_stale_reply(self):
        self.start()
        self.covered.add(self.key)
        self.assertFalse(self.tick())
        self.race.begin(32,self.base)
        self.covered.remove(self.key)
        self.reply(self.word)
        self.assertFalse(self.tick())
        self.assertNotIn(self.key,self.covered)
        self.assertEqual(self.proc.stdin.getvalue(),
                         f'{self.raw}\ncancel\n{self.raw}\n'.encode())
        self.assertFalse(list(self.root.iterdir()))

    def test_no_request_above_limit(self):
        self.tx.write(b'ready\n')
        self.covered.pop()
        self.assertFalse(self.tick())
        self.assertEqual(self.proc.stdin.getvalue(),b'')

    def test_failure_leaves_gpu_in_control(self):
        self.start()
        self.reply(' '.join([self.word]*24))
        with redirect_stderr(io.StringIO()):
            self.assertFalse(self.tick())
        self.assertTrue(self.race.disabled)
        self.assertFalse(list(self.root.iterdir()))
        self.assertNotIn(self.key,self.covered)

    def test_helper_exit(self):
        self.proc.poll=lambda:1
        with redirect_stderr(io.StringIO()):
            self.assertFalse(self.tick())
        self.assertTrue(self.race.disabled)
        self.assertFalse(list(self.root.iterdir()))


    def test_prepare_then_reuse_without_another_search(self):
        from prepare_cpu import prepare
        self.tx.write(b'ready\n')
        args=SimpleNamespace(families=[31],dest=self.root,binary=None,
                             tables=None,threads=2,ms=1000)
        self.reply(self.word)
        with (patch('prepare_cpu.helper',return_value=nullcontext(self.proc)),
              patch('prepare_cpu.catalogue_bases',return_value={31:self.base}),
              patch('prepare_cpu.targets',return_value={31:[(self.key,self.raw)]}),
              redirect_stdout(io.StringIO())):
            prepare(args)
            self.tx.write(b'ready\n')
            prepare(args)
        self.assertEqual(self.proc.stdin.getvalue(),(self.raw+'\n').encode())
        dest=self.root/'axis31.23/ahead.json'
        self.assertEqual(read(dest),bundle(31,self.base,self.words))

    def test_benchmark_selection(self):
        from cpu_bench import sample,requested
        lines=['progress 31 23 1 96 11518 2', 'progress 31 23 3 96 11520 3',
               'progress 32 23 1 96 11519 4', 'progress 32 23 3 96 11520 6',
               'progress 33 23 1 96 11519 7', 'progress 33 23 2 96 11519 8',
               'progress 33 23 3 96 11520 12','progress 34 23 1 96 11519 14']
        log='\n'.join(lines)
        self.assertEqual(sample(log,1,1),({33:3},{33:(1,2.5)}))
        with self.assertRaises(ValueError): sample(log,1,2)
        queries='start 33 23 96\n{"shard":8}\n{"shard":4}\n'
        self.assertEqual(requested(queries),{33:[8,4]})
        with self.assertRaises(ValueError): requested(queries*2)

    def test_untrusted_evidence(self):
        obj=bundle(31,self.base,self.words)
        wrong=next(iter(self.covered))
        for bad in (dict(obj,base='1'),dict(obj,family=32),dict(obj,version=True),
                    dict(obj,solutions={}),dict(obj,solutions={wrong:[self.raw,self.word]}),
                    dict(obj,solutions={self.key:[self.raw,self.word+' '+self.word]}),
                    dict(obj,solutions={self.key:[self.raw,'']})):
            with self.assertRaises(ValueError):
                list(unpack(bad,31,self.base))
        f=self.root/'ahead.json'
        write(f,obj)
        self.assertEqual(len(list(supplied(self.root,31,self.base))),1)
        f.write_bytes(f.read_bytes()[:-1])
        with self.assertRaises(ValueError):
            list(supplied(self.root,31,self.base))


if __name__=='__main__':
    unittest.main()
