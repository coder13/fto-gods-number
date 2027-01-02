"""Mock-only tests. No credentials, network or app-server required."""
import io
import json
import unittest
from unittest.mock import Mock, call, patch

import runpod_guard as guard


ID = 'pod123'
NAME = 'fto-trial-0123456789abcdef'
POD = {'id': ID, 'name': NAME}
GET = call('get-pod', {'id': ID})
DELETE = call('delete-pod', {'id': ID})
LIST = call('list-pods', {'includeClusterPods': True})


def listing(*pods, more=False):
    return {'pods': list(pods), 'pagination': {
        'returned': len(pods), 'hasNextPage': more, 'nextCursor': 'next' if more else None}}


class GuardTest(unittest.TestCase):
    def test_lost_ack_and_stale_listing(self):
        api = Mock(side_effect=[{'pod': POD}, TimeoutError(), listing(POD),
                                POD, 'done', listing({'id': 'other', 'name': NAME})])
        self.assertTrue(guard.cleanup(api, ID, NAME, sleep=Mock()))
        self.assertEqual(api.call_args_list, [GET, DELETE, LIST] * 2)

    def test_invalid_name(self):
        api = Mock()
        for name in ('prod', 'fto-trial-xxx', NAME + '\n', NAME + '-other'):
            with self.assertRaises(ValueError):
                guard.cleanup(api, ID, name)
        api.assert_not_called()

    def test_mismatch_on_retry(self):
        for pod in ({'id': 'other', 'name': NAME}, {'id': ID, 'name': 'prod'}, {}):
            api = Mock(side_effect=[POD, 'done', listing(POD), pod])
            with self.assertRaises(ValueError):
                guard.cleanup(api, ID, NAME, sleep=Mock())
            self.assertEqual(api.call_args_list, [GET, DELETE, LIST, GET])

    def test_already_gone(self):
        api = Mock(side_effect=[RuntimeError(), listing()])
        self.assertTrue(guard.cleanup(api, ID, NAME))
        self.assertEqual(api.call_args_list, [GET, LIST])

    def test_fail_closed(self):
        for response in (listing(more=True), listing(POD), listing({}), {}, TimeoutError()):
            api = Mock(side_effect=[TimeoutError(), response] * 5)
            self.assertFalse(guard.cleanup(api, ID, NAME, sleep=Mock()))
            self.assertEqual(api.call_args_list, [GET, LIST] * 5)

    @patch('runpod_guard.signal')
    @patch('runpod_guard.subprocess.Popen')
    def test_wrong_server(self, popen, signal):
        api = guard.Runpod()
        api.rpc = Mock(side_effect=[{}, None, {'thread': {'id': 't'}},
                                    {'data': [{'name': 'other', 'tools': {'get-pod': {}}}]}])
        with self.assertRaisesRegex(RuntimeError, 'unexpected MCP server'):
            api('get-pod', {'id': ID})
        self.assertEqual(api.rpc.call_count, 4)
        popen.return_value.terminate.assert_called_once()

    @patch('runpod_guard.signal')
    @patch('runpod_guard.Runpod')
    @patch('runpod_guard.time')
    @patch('sys.stdout', new_callable=io.StringIO)
    def test_cli_observes_by_default(self, log, clock, client, signal):
        clock.time.return_value = 100
        api = client.return_value
        api.return_value = dict(POD, status='RUNNING', stopAt=120)
        for opts in ([], ['--observe-only']):
            with self.subTest(opts=opts), patch('sys.argv', ['guard', ID, NAME, '100', *opts]):
                api.reset_mock()
                self.assertEqual(guard.main(), 0)
                self.assertEqual(api.call_args_list, [GET])
                api.close.assert_called_once()
        self.assertEqual(log.getvalue().count('no deletion requested'), 2)

    @patch('runpod_guard.signal')
    @patch('runpod_guard.subprocess.Popen')
    @patch('runpod_guard.time')
    @patch('sys.argv', ['guard', ID, NAME, '100', '--delete-at-cutoff'])
    @patch('sys.stdout', new_callable=io.StringIO)
    def test_cli_explicit_cleanup(self, log, clock, popen, signal):
        clock.time.side_effect = [99, 100]
        proc = popen.return_value
        proc.stdin = Mock()
        replies = [
            {}, None, {'thread': {'id': 't'}},
            {'data': [{'name': 'runpod', 'tools': {
                k: {} for k in ('get-pod', 'delete-pod', 'list-pods')}}]},
            {'structuredContent': POD}, {'content': [{'text': 'done'}]},
            {'content': [{'text': json.dumps(listing())}]},
        ]
        proc.stdout = io.StringIO('{"method":"notification"}\n' + ''.join(
            json.dumps({'id': i, 'result': reply}) + '\n'
            for i, reply in enumerate(replies, 1) if reply is not None))
        self.assertEqual(guard.main(), 0)
        clock.sleep.assert_called_once_with(1)
        proc.terminate.assert_called_once()
        self.assertEqual(log.getvalue(), 'armed\nconfirmed absent\n')


if __name__ == '__main__':
    unittest.main()
