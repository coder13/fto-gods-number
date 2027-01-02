"""Exercise the real upload commands offline, even with assertions disabled."""
import hashlib
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import runpod_target_upload as up


class UploadTest(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.src=self.root/'archive'
        self.src.write_bytes(b'abc'*1300)
        self.scripts=[]
        self.lose=None

    def call(self,tool,args):
        if tool=='get-pod':
            return dict(id='test',name='fto-trial-01234567')
        self.assertEqual(tool,'exec-pod')
        cmd=args['body']['command']
        self.assertLessEqual(len(cmd),256)
        self.assertLessEqual(max(map(len,cmd)),4096)
        script=cmd[3]
        self.scripts.append(script)
        # On launch, record the exact command without ever starting a job.
        code=script.replace("Path('/tmp')",f'Path({str(self.root)!r})')
        if script==up.LAUNCH:
            code=code.replace('p=subprocess.Popen(','''def capture(argv,**kw):
        (root/'started').write_text(json.dumps(argv))
        return type('Result',(),{'pid':7})()
    p=capture(''')
        result=subprocess.run([sys.executable,'-O','-B','-c',code,*cmd[4:]],
                              capture_output=True,text=True)
        if script==up.PUT and self.scripts.count(script)==self.lose:
            raise TimeoutError()
        return dict(exitCode=result.returncode,timedOut=False,truncated=False,stdout=result.stdout)

    def test_retry(self):
        self.lose=3
        with self.assertRaises(TimeoutError):
            up.upload(self.call,'test',self.src,1024)
        sha=up.upload(self.call,'test',self.src,1024)
        self.assertEqual(self.scripts.count(up.PUT),4)
        self.assertEqual((self.root/f'fto-upload-{sha}').read_bytes(),self.src.read_bytes())
        self.scripts.clear()
        self.assertEqual(up.upload(self.call,'test',self.src,1024),sha)
        self.assertEqual(self.scripts,[up.STATUS])
        (self.root/f'fto-upload-{sha}').write_bytes(b'bad')
        with self.assertRaises(RuntimeError):
            up.upload(self.call,'test',self.src,1024)

    def test_corrupt_part(self):
        self.lose=1
        with self.assertRaises(TimeoutError): up.upload(self.call,'test',self.src,1024)
        next(self.root.glob('fto-part-*')).write_bytes(b'bad')
        with self.assertRaisesRegex(ValueError,'changed remote part'):
            up.upload(self.call,'test',self.src,1024)

    @patch('next_cpu.launched')
    def test_main(self,launched):
        import json
        argv=['upload','test','fto-trial-01234567',str(self.src),'--seconds','10']
        with patch.object(sys,'argv',argv),patch.object(up,'Runpod',return_value=unittest.mock.Mock(side_effect=self.call)):
            up.main()
            args=json.loads((self.root/'started').read_text())
            self.assertEqual(Path(args[2]).read_bytes(),up.BOOTSTRAP.read_bytes())
            self.assertEqual(Path(args[3]).read_bytes(),self.src.read_bytes())
            self.assertEqual(args[4:],[hashlib.sha256(self.src.read_bytes()).hexdigest(),'--seconds','10'])
            with self.assertRaises(RuntimeError): up.main()
            launched.assert_called_once_with(hashlib.sha256(self.src.read_bytes()).hexdigest())

    @patch('next_cpu.launched')
    def test_missing_launch_ack_keeps_request(self,launched):
        argv=['upload','test','fto-trial-01234567',str(self.src),'--seconds','10']
        def call(tool,args):
            if tool=='exec-pod' and args['body']['command'][3]==up.LAUNCH:
                return dict(exitCode=0,timedOut=False,truncated=False,stdout='')
            return self.call(tool,args)
        with patch.object(sys,'argv',argv),patch.object(up,'Runpod',return_value=unittest.mock.Mock(side_effect=call)):
            with self.assertRaisesRegex(RuntimeError,'launch acknowledgement'): up.main()
        launched.assert_not_called()

    def test_bad_ack(self):
        def failed(*_):
            return dict(exitCode=0,timedOut=False,truncated=False,stdout='')
        with self.assertRaisesRegex(RuntimeError,'acknowledgement'):
            up.upload(failed,'test',self.src,524288)


if __name__=='__main__':
    unittest.main()
