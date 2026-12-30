"""Stage and retrieve complete projection blocks around a standalone CUDA worker.

Run stage and fetch from data/upper. Run work on the CUDA host in the
directory holding q8 and the plan files. All inputs are published atomically.
"""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import re
import subprocess as sp
import time


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def wait(test, seconds, interval):
    start = time.monotonic()
    while not test():
        if time.monotonic()-start > seconds:
            raise TimeoutError('input did not arrive before the idle limit')
        time.sleep(interval)


def remote(host, command):
    return sp.check_output(['ssh', '-o', 'ConnectTimeout=12', host, command], text=True,
                           timeout=50).strip()


def transfer(action, i, host, directory, idle):
    import uniform_blocks as blocks
    plan = blocks.path(i, 'plans')
    result = blocks.path(i, 'fast')
    wait(plan.is_file, idle, 3)
    expected = digest(plan)
    prefix = f'cd {directory} && '
    if action == 'stage':
        tmp = plan.name + '.upload'
        sp.run(['scp', '-q', plan, f'{host}:{directory}/{tmp}'], check=True, timeout=120)
        answer = remote(host, prefix +
            f'echo "{expected}  {tmp}" | sha256sum -c - >/dev/null && '
            f'mv {tmp} {plan.name} && echo {expected} >r{i}.sent && '
            f'mv r{i}.sent r{i}.ready && echo {expected}')
        assert answer == expected
        print(i, expected, flush=True)
    else:
        done = f'r{i}.receipt'
        wait(lambda: remote(host, prefix + f'if test -f {done}; then echo yes; fi') == 'yes',
             idle, 12)
        x, y = remote(host, prefix + f'cat {done}').split()
        assert x == expected and re.fullmatch('[a-f0-9]{64}', y)
        tmp = blocks.path(i, 'fetch')
        sp.run(['scp', '-q', f'{host}:{directory}/{result.name}', tmp], check=True, timeout=120)
        assert digest(tmp) == y
        tmp.replace(result)
        blocks.validate(i)


def work(i, gpu, idle):
    plan, result = Path(f'r{i}.plans'), Path(f'r{i}.fast')
    ready, receipt = Path(f'r{i}.ready'), Path(f'r{i}.receipt')
    wait(ready.is_file, idle, 4)
    x = digest(plan)
    assert x == ready.read_text().strip()
    if receipt.is_file():
        assert receipt.read_text().split() == [x, digest(result)]
        print(i, 'verified existing', flush=True)
        return
    temp = Path(f'r{i}.working')
    with temp.open('wb') as out:
        sp.run(['./'+gpu, plan, 'fast'], stdout=out, check=True)
    temp.replace(result)
    y = digest(result)
    temp.write_text(f'{x} {y}\n')
    temp.replace(receipt)
    print(i, x, y, flush=True)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['stage','work','fetch'])
    parser.add_argument('--first', type=int, required=True)
    parser.add_argument('--until', type=int, required=True)
    parser.add_argument('--remote')
    parser.add_argument('--gpu', choices=['sieve','q4','q8'], default='q8')
    parser.add_argument('--idle', type=int, default=3600)
    parser.add_argument('--after', help='wait for this local file before starting')
    args = parser.parse_args()
    assert 0 <= args.first < args.until <= 766 and args.idle > 0
    if args.action != 'work':
        host, directory = args.remote.split(':',1)
        if (not re.fullmatch(r'[a-zA-Z0-9_.@-]+',host) or host.startswith('-')
                or not re.fullmatch(r'/[a-zA-Z0-9_./-]+',directory)):
            raise ValueError('invalid remote host or path')
    if args.after:
        wait(Path(args.after).is_file, args.idle, 5)
    for i in range(args.first, args.until):
        if args.action == 'work':
            work(i, args.gpu, args.idle)
        else:
            for attempt in range(4):
                try:
                    transfer(args.action, i, host, directory, args.idle)
                    break
                except (sp.CalledProcessError, sp.TimeoutExpired):
                    if attempt == 3:
                        raise
                    time.sleep(15)
