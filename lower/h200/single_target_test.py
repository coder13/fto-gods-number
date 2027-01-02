"""Small CPU regression tests for single_target. All tables live in temporary storage."""
from single_target import *
from twist_ball import key

def reject(fn):
    try:
        fn()
    except (ValueError,RuntimeError,AssertionError,StopIteration):
        return
    raise AssertionError('invalid input or receipt accepted')

def tests(tmp,reference):
    model_path=reference or setup_model(tmp)
    require(digest(model_path)==MODEL_SHA,'wrong test model')
    exe=tmp/'engine'
    subprocess.run(['c++','-std=c++17','-march=native','-O3','-pthread',
                    str(HERE/'single_target.cpp'),'-o',exe],check=True)
    def run(name,w,cfg):
        root=tmp/name;root.mkdir()
        (root/'model').symlink_to(model_path.resolve())
        case=root/'case.tsv'
        state=play(solved,[int(i,16) for i in w])
        case.write_text(f'{name}\t{state.hex()}\t{w}\n')
        prepare(root,case)
        with (root/'run.log').open('w')as f,(root/'run.err').open('w')as g:
            v=subprocess.run([exe,*map(str,layout(*cfg))],cwd=root,stdout=f,stderr=g)
        v.check_returncode()
        (root/'run.exit').write_text('0\n')
        a=seal(root,cfg,exe)['result']
        require(a==read_receipt(root)['result'],'repeat verification')
        print(name,a['status'],a.get('solution','-'),flush=True)
        return root,a
    # Known 24-turn input, used solely for comparing every short endpoint.
    mixed='9292021656a41402f590ef42'
    root,neg=run('mixed',mixed,[2,2,2,3,'audit',0,N,1])
    require(neg['status']=='conditional_exclusion','depth-eight exclusion')
    require(merge([root])['depth']==8,'complete merge')
    data=(root/'buckets.tsv').read_bytes()
    (root/'buckets.tsv').write_bytes(data[:-40])
    reject(lambda:read_receipt(root))
    reject(lambda:verify_run(root,[2,2,2,3,'audit',0,N,1]))
    (root/'buckets.tsv').write_bytes(data)
    files=[]
    for i in range(2):
        d,q=run('parity'+str(i),mixed,[2,1,2,3,'raw',i,N//2,2])
        require(q['status']=='partial','incomplete range')
        files.append(d)
    reject(lambda:merge(files[:1]))
    reject(lambda:merge([files[0],files[0]]))
    require(merge(files)['depth']==7,'disjoint interleaving')
    # The first two moves end in an edge orbit with a nonidentity tie.
    q=key(play(solved,[0,1]))[24:36]
    offset=19*60+24*11520+576*120+1881*13
    raw=model_path.read_bytes()
    require(raw[offset:offset+12]==q and raw[offset+12]==2,'tied test orbit')
    for mode in ('audit','raw'):
        _,p=run('tied'+mode,'0134',[1,1,1,3,mode,1881,1,1])
        require(p['status']=='witness' and p['turns']==4,'missing tied solution')
    # The direct test also enumerates the empty continuation and all short words.
    _,x=run('short','0',[1,1,1,3,'audit',0,N,1])
    require(x['status']=='witness','missed a short answer')
    print('PASS. Direct framed words, ties, short paths, incomplete, corrupt and overlapping receipts.')

if __name__=='__main__':
    require(__debug__,'enable assertions')
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--model',type=Path)
    a=ap.parse_args()
    with TemporaryDirectory()as d:tests(Path(d),a.model)
