"""Offline round-trip tests for the Runpod receipt copier."""
from pathlib import Path
import subprocess
import tempfile
import unittest

from runpod_pull import copy


class CopierTest(unittest.TestCase):
    def test_round_trip_and_identity(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/'remote'
            dest=Path(tmp)/'local'
            folder=root/'data/search/axis1245.23'
            folder.mkdir(parents=True)
            (folder/'plan.json').write_text('plan')
            (folder/'0000001.json').write_text('receipt')
            (root/'search.log').write_text('progress')

            def call(tool,args):
                if tool=='get-pod':
                    return {'id':'test','name':'fto-trial-12345678'}
                self.assertEqual(tool,'exec-pod')
                cmd=args['body']['command']
                cmd[3]=cmd[3].replace('/tmp/fto-trial',str(root))
                result=subprocess.run(cmd,check=True,capture_output=True,text=True)
                return dict(exitCode=0,timedOut=False,truncated=False,stdout=result.stdout)

            self.assertEqual(copy(call,'test','fto-trial-12345678',dest),(2,False))
            self.assertEqual((dest/'data/search/axis1245.23/0000001.json').read_text(),'receipt')
            self.assertEqual((dest/'search.log').read_text(),'progress')
            (root/'exitcode').write_text('0')
            self.assertEqual(copy(call,'test','fto-trial-12345678',dest),(2,True))
            with self.assertRaises(ValueError):
                copy(call,'test','fto-trial-87654321',dest)


if __name__=='__main__':
    unittest.main()
