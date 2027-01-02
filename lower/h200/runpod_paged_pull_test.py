"""Offline checks for the large-index fallback."""
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import runpod_paged_pull as paged


class PagedTest(unittest.TestCase):
    def test_pages_and_digest(self):
        jobs=[31,32,33,34]
        def files(subset):
            return [f'data/search/axis{i}.23/0000000.json' for i in subset]
        def data(name):
            return name.encode()
        def execute(call,pod,mode,subset):
            ids=json.loads(subset)
            if len(ids)>2:
                raise paged.delta.TooLarge()
            paths=files(ids)
            h=hashlib.sha256()
            for p in paths:
                h.update(p.encode()+b'\0'+hashlib.sha256(data(p)).digest())
            return jobs,paths,True,h.hexdigest(),{'exitcode':'MAo='}
        def fetch(call,pod,dest,paths):
            for p in paths:
                target=dest/p
                target.parent.mkdir(parents=True,exist_ok=True)
                target.write_bytes(data(p))
        with TemporaryDirectory() as tmp, patch.object(paged.delta,'execute',execute), \
                patch.object(paged.delta,'fetch',fetch):
            n,done,_=paged.page(None,'pod',Path(tmp),jobs,jobs)
            self.assertEqual(n,4)
            self.assertTrue(done)
            for p in files(jobs):
                self.assertEqual((Path(tmp)/p).read_bytes(),data(p))

    def test_remote_syntax(self):
        compile(paged.delta.REMOTE,'remote','exec')
        self.assertIn('allowed=set',paged.delta.REMOTE)


if __name__=='__main__':
    unittest.main()
