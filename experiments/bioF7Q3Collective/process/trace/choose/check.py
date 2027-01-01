from pathlib import Path
s=Path('stats.py').read_text()
s=s[:s.index('d=np.loadtxt')]+'''b=np.fromfile(sys.argv[1]+'.bin',dtype=np.uint8).reshape(n,2,3,21,2,6)
u,z,r,l,h=np.moveaxis(b[...,:5],-1,0)
'''+s[s.index('def score'):]
s=s.replace('m=sign*(d[...,10+j]-t)>0','m=(b[...,5]>>j)&1')
s=s[:s.index('if dev:\n settings')]+s[s.index('else:settings'):].replace('else:settings','settings')
exec(s)
