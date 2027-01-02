import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import runpod_compact_pull as compact


class CompactTests(unittest.TestCase):
    def test_roundtrip_and_immutable(self):
        name = 'data/search/axis31.23/0000001.json'
        with TemporaryDirectory() as tmp:
            s = compact.Store(Path(tmp))
            raw = b'{"data":123}' * 100
            s.put({name: raw})
            self.assertTrue(s.has(name))
            self.assertEqual(s.get(name), raw)
            self.assertEqual(s.names(31), [name])
            with self.assertRaises(ValueError):
                s.put({name: b'changed'})
            with self.assertRaises(ValueError):
                s.put({'../escape': raw})
            s.close()
            s = compact.Store(Path(tmp))
            self.assertEqual(s.get(name), raw)
            s.db.execute('UPDATE receipts SET data=?', (b'bad',))
            with self.assertRaises(Exception):
                s.get(name)
            s.close()

    def test_remote_digest(self):
        name = 'data/search/axis31.23/0000001.json'
        raw = b'{"data":123}'
        with TemporaryDirectory() as tmp:
            s = compact.Store(Path(tmp))
            s.put({name: raw})
            h = hashlib.sha256(name.encode() + b'\0' + hashlib.sha256(raw).digest()).hexdigest()
            with patch.object(compact.delta, 'execute', return_value=h):
                compact.verify(None, 'pod', s, [name])
            with patch.object(compact.delta, 'execute', return_value='wrong'):
                with self.assertRaises(ValueError):
                    compact.verify(None, 'pod', s, [name])
            s.close()


if __name__ == '__main__':
    unittest.main()
