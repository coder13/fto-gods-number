"""Local tests of one-batch staging, with no GPU, network or real launch."""
from contextlib import redirect_stderr,redirect_stdout
import io
import os
from pathlib import Path
import tarfile
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from cpu_assist import helper
import next_cpu as queue
from run import sha
from target_bootstrap import prepare
from target_stage import build,ENGINE_SHA


class NextCpuTest(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.local=self.root/'cpu'
        switch=patch.object(queue,'ROOT',self.local)
        switch.start()
        self.addCleanup(switch.stop)
        self.bin=self.root/'test-elf'
        self.raw=b'\x7fELF\x02\x01\x01'+bytes(11)+b'\x3e\x00--in-memory'
        self.bin.write_bytes(self.raw)

    def test_wrong_platform_and_changed_binary(self):
        self.bin.write_bytes(b'not a Linux executable')
        with self.assertRaises(ValueError): queue.queue(self.bin)
        self.assertIsNone(queue.pending())
        self.bin.write_bytes(self.raw)
        queue.queue(self.bin)
        with self.assertRaisesRegex(ValueError,'already queued'):
            queue.queue(self.bin)
        self.assertEqual(len(list(self.local.glob('*.bin'))),1)
        next(self.local.glob('*.bin')).write_bytes(b'corrupt')
        with self.assertRaisesRegex(ValueError,'changed CPU'): queue.pending()

    def test_staging_and_acknowledgement(self):
        queue.queue(self.bin)
        with redirect_stdout(io.StringIO()),redirect_stderr(io.StringIO()):
            a=self.root/'first.tgz'
            build([666],[],None,a)
            digest=sha(a.read_bytes())
            dest=self.root/'worker'
            prepare(a,digest,dest)
            self.assertEqual(sha((dest/'data/bin/engine').read_bytes()),ENGINE_SHA)
            binary=dest/'data/bin/target-cpu'
            self.assertTrue(os.access(binary,os.X_OK))
            self.assertEqual(binary.read_bytes(),self.raw)
            script=(dest/'lower/h200/runpod_resume_target.sh').read_text()
            self.assertIn('--cpu-helper data/bin/target-cpu --cpu-in-memory',script)
            self.assertIn('--cpu-threads 2 --cpu-ms 30000 --cpu-left 1',script)
            other=self.root/'gpu-only.tgz'
            build([666],[],None,other,use_queue=False)
            with tarfile.open(other) as tar:
                self.assertNotIn('data/bin/target-cpu',tar.getnames())
            self.assertFalse(queue.launched(sha(other.read_bytes())))
            self.assertEqual(queue.pending()[1],self.raw)
            self.assertTrue(queue.launched(digest))
            self.assertIsNone(queue.pending())
            self.assertFalse(queue.launched(digest))
            queue.queue(self.bin)
            self.assertFalse(queue.launched(digest))
            self.assertEqual(queue.pending()[1],self.raw)

    def test_spawn_error_keeps_gpu_available(self):
        with redirect_stderr(io.StringIO()) as log:
            with helper(self.root/'absent',None,2,30000) as cpu:
                self.assertIsNone(cpu)
        self.assertIn('cpu-disabled',log.getvalue())


if __name__=='__main__':
    unittest.main()
