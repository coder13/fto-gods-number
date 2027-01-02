import hashlib,subprocess,sys
root=sys.argv[1]
def read(key):
    return subprocess.check_output(['git','-C',root,'show','10ebc386:'+key])
manifest='upper/results/run32/SHA256SUMS'
lines=read(manifest).decode().splitlines()
print('Revision', subprocess.check_output(['git','-C',root,'rev-parse','10ebc386']).decode().strip())
print('Manifest equals live copy',read(manifest)==open(root+'/'+manifest,'rb').read())
for line in lines:
    digest,name=line.split(None,1)
    assert hashlib.sha256(read(name)).hexdigest()==digest,name
print('PASS',len(lines),'SHA256 checks at pinned revision')
