from pathlib import Path
import subprocess,concurrent.futures,sys
base=Path('../bioF7S3/r10.txt').read_text().split()+['DLY','0']
def args(a):return base+('DM 19' if a[0]=='R' else 'DM 26 AGE .5 SC 8').split()
def go(j):
    i,a=j
    dst=Path('jobs')/(str(i)+a)
    if not dst.exists():
        z=subprocess.check_output(['./study',str(i),a]+args(a),text=True)
        assert len(z.splitlines())==(43 if len(a)==1 else 7)
        dst.with_suffix('.tmp').write_text(z)
        dst.with_suffix('.tmp').replace(dst)
    return ''.join(f'{i},{a},'+r+'\n' for r in dst.read_text().splitlines())
if __name__=='__main__':
    Path('jobs').mkdir(exist_ok=True)
    jobs=[(i,a) for i in range(486000,486016) for a in ['R','E','RG','EG']]
    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        data=''.join(pool.map(go,jobs))
    Path('raw.csv').write_text(data)
