"""Launch an isolated relief queue on an existing, completed trial pod.

This never stops or deletes a pod and does not alter the original trial.
Use a separate destination and the same archive SHA for copying.
"""
import argparse
import hashlib
from pathlib import Path
import re
import sys

from runpod_guard import Runpod, validate
from runpod_pull import verify_identity
from runpod_target_upload import BOOTSTRAP, upload

LAUNCH = """
import hashlib,pathlib,re,subprocess,sys
sha,boot,seconds=sys.argv[1:]
def check(x):
    if not x: raise ValueError('relief validation failed')
def digest(p):
    check(p.is_file() and not p.is_symlink())
    return hashlib.sha256(p.read_bytes()).hexdigest()
check(re.fullmatch('[0-9a-f]{64}',sha) and re.fullmatch('[0-9a-f]{64}',boot))
check(0<int(seconds)<=14400)
tmp=pathlib.Path('/tmp')
archive=tmp/('fto-upload-'+sha)
script=tmp/('fto-upload-'+boot)
root=tmp/('fto-relief-'+sha)
check(digest(archive)==sha and digest(script)==boot)
check(not root.exists() and not root.is_symlink())
with (tmp/('fto-relief-launch-'+sha+'.log')).open('xb') as log:
    p=subprocess.Popen(['python3','-B',str(script),str(archive),sha,
                        '--root',str(root),'--seconds',seconds],
                       start_new_session=True,stdin=subprocess.DEVNULL,
                       stdout=log,stderr=subprocess.STDOUT)
print(p.pid)
"""


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='action',required=True)
    launch=sub.add_parser('launch')
    launch.add_argument('pod')
    launch.add_argument('name')
    launch.add_argument('archive',type=Path)
    launch.add_argument('--seconds',type=int,default=10800)
    copy=sub.add_parser('copy')
    copy.add_argument('pod')
    copy.add_argument('name')
    copy.add_argument('sha')
    copy.add_argument('manifest',type=Path)
    copy.add_argument('dest',type=Path)
    args=parser.parse_args()
    validate(args.pod,args.name)
    if args.action=='copy':
        if not re.fullmatch('[0-9a-f]{64}',args.sha):
            parser.error('invalid archive digest')
        import runpod_delta_pull as delta
        old="pathlib.Path('/tmp/fto-trial').resolve()"
        if delta.REMOTE.count(old)!=1:
            raise ValueError('unexpected remote copier')
        delta.REMOTE=delta.REMOTE.replace(old,
            "pathlib.Path('/tmp/fto-relief-"+args.sha+"').resolve()")
        sys.argv=[sys.argv[0],str(args.manifest),args.pod,args.name,str(args.dest),'--keep-pod']
        return delta.main()
    if not 0<args.seconds<=14400:
        parser.error('invalid time limit')
    call=Runpod()
    try:
        verify_identity(call,args.pod,args.name)
        sha=upload(call,args.pod,args.archive,512*1024)
        boot=upload(call,args.pod,BOOTSTRAP,512*1024)
        reply=call('exec-pod',{'id':args.pod,'body':{'command':[
            'python3','-B','-c',LAUNCH,sha,boot,str(args.seconds)]}})
        if reply['exitCode'] or reply['timedOut'] or reply['truncated']:
            raise RuntimeError('launch unconfirmed; inspect before retrying')
        pid=reply['stdout'].strip()
        if not pid.isdigit() or int(pid)<=0:
            raise RuntimeError('launch unconfirmed; inspect before retrying')
        print('started relief',pid,'archive',sha,flush=True)
    finally:
        call.close()


if __name__=='__main__':
    raise SystemExit(main())
