"""Independent local observer for a named Runpod trial.

Launch with start_new_session=True and a persistent log. The Mac must stay
awake and online. Deletion at cutoff requires --delete-at-cutoff.
"""
import argparse
import json
import math
import re
import signal
import subprocess
import time


def validate(pod_id, name):
    if not re.fullmatch(r'[a-zA-Z0-9_-]+', pod_id) or not re.fullmatch(
            r'fto-trial-[0-9a-f]{8,}', name):
        raise ValueError('invalid trial identity')


def absent(result, pod_id):
    pods = result['pods']
    if not isinstance(pods, list) or any(
            not isinstance(p['id'], str) or not p['id'] or p['id'] == pod_id
            for p in pods):
        return False
    page = result['pagination']
    return (page['returned'] == len(pods)
            and page['hasNextPage'] is False
            and page['nextCursor'] is None)


def cleanup(call, pod_id, name, *, sleep=time.sleep):
    """Return True only on verified absence. Never retry an identity mismatch."""
    validate(pod_id, name)
    for delay in (0, 2, 4, 8, 12):
        if delay:
            sleep(delay)
        try:
            result = call('get-pod', {'id': pod_id})
            pod = result.get('pod', result)
        except Exception:
            pod = None  # Already terminated, or lookup failed.
        if pod is not None:
            if not isinstance(pod, dict) or (pod.get('id'), pod.get('name')) != (pod_id, name):
                raise ValueError('trial identity mismatch')
            try:
                call('delete-pod', {'id': pod_id})
            except Exception:
                pass  # A lost acknowledgement need not mean a failed deletion.
        try:
            if absent(call('list-pods', {'includeClusterPods': True}), pod_id):
                return True
        except Exception:
            pass
    return False


def timeout(*_):
    raise TimeoutError()


class Runpod:
    """Serial CLI adapter. Restart a wedged app-server on the next request."""
    proc = None
    seq = 0

    def close(self):
        if self.proc is not None:
            proc, self.proc = self.proc, None
            proc.terminate()
            try:
                proc.wait(timeout=2)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
            proc.stdin.close()
            proc.stdout.close()

    def rpc(self, method, params, notify=False):
        self.seq += 1
        msg = dict(jsonrpc='2.0', method=method, params=params)
        if not notify:
            msg['id'] = self.seq
        print(json.dumps(msg), file=self.proc.stdin, flush=True)
        if notify:
            return
        for line in self.proc.stdout:
            reply = json.loads(line)
            if reply.get('id') == self.seq and 'method' not in reply:
                return reply['result']
        raise EOFError()

    def start(self):
        self.proc = subprocess.Popen(['codex', 'app-server'], stdin=subprocess.PIPE,
                                     stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                     text=True)
        self.rpc('initialize', {'clientInfo': {'name': 'runpod_guard', 'version': '1.0'},
                                'capabilities': {'experimentalApi': True}})
        self.rpc('initialized', {}, notify=True)
        self.thread = self.rpc('thread/start', {'ephemeral': True})['thread']['id']
        servers = self.rpc('mcpServerStatus/list', {'serverName': 'runpod',
                           'threadId': self.thread, 'detail': 'toolsAndAuthOnly'})
        server = servers['data'][0]
        if server.get('name') != 'runpod':
            raise RuntimeError('unexpected MCP server')
        self.tools = server['tools']

    def __call__(self, tool, args):
        signal.alarm(25)
        try:
            if self.proc is None:
                self.start()
            if tool not in self.tools:
                raise RuntimeError()
            result = self.rpc('mcpServer/tool/call', {'threadId': self.thread,
                              'server': 'runpod', 'tool': tool, 'arguments': args})
        except Exception:
            signal.alarm(0)
            self.close()
            raise
        finally:
            signal.alarm(0)
        if result.get('isError'):
            raise RuntimeError()
        if result.get('structuredContent') is not None:
            return result['structuredContent']
        if tool != 'delete-pod':
            return json.loads(result['content'][0]['text'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pod_id')
    parser.add_argument('name')
    parser.add_argument('cutoff', type=float)
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--observe-only', action='store_true',
                      help='report provider status without deleting (default)')
    mode.add_argument('--delete-at-cutoff', action='store_true',
                      help='explicitly permit deletion at cutoff')
    args = parser.parse_args()
    signal.signal(signal.SIGALRM, timeout)
    call = Runpod()
    try:
        validate(args.pod_id, args.name)
        if not math.isfinite(args.cutoff):
            raise ValueError()
        print('armed', flush=True)
        while True:
            remaining = args.cutoff - time.time()
            if remaining <= 0:
                break
            time.sleep(min(remaining, 2))
        if not args.delete_at_cutoff:
            try:
                result = call('get-pod', {'id': args.pod_id})
                pod = result.get('pod', result)
                if (pod.get('id'), pod.get('name')) != (args.pod_id, args.name):
                    raise ValueError('trial identity mismatch')
                print('observed status', pod.get('status'), 'stopAt',
                      pod.get('stopAt'), 'no deletion requested', flush=True)
                return 0
            except Exception as exc:
                print('status unconfirmed', type(exc).__name__,
                      'no deletion requested', flush=True)
                return 1
        if cleanup(call, args.pod_id, args.name):
            print('confirmed absent')
            return 0
        print('cleanup unconfirmed')
        return 1
    except ValueError:
        print('refused invalid cutoff or trial identity')
        return 2
    finally:
        call.close()


if __name__ == '__main__':
    raise SystemExit(main())
