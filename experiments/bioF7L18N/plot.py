import csv,statistics
from pathlib import Path
def read(n):return list(csv.DictReader(open(n+'.csv')))
g=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 392" font-family="sans-serif"><rect width="960" height="392" fill="white"/>']
def label(x,y,t,size=14,col='#152c46',anchor='start'):
    g.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{col}">{t}</text>')
label(34,34,'L18N    /    Exact recall by training history',23)
label(34,60,'Four development seeds   ·   Mean accuracy (%)   ·   A only')
main=read('curves');ext=read('extended')
for i in range(2):
    x=48+i*478
    label(x,98,['Same update budget','Repeated 4,096-update blocks'][i],17)
    for v in range(0,61,15):
        y=300-3.1*v
        label(x-7,y+5,v,13,anchor='end')
        g.append(f'<path d="M{x} {y}h392" stroke="#d8e1ea"/>')
    for t in ([1,4,8,12,16] if i else [0,1024,2048,3072,4096]):
        label(x+392*((t-1)/15 if i else t/4096),321,t,12,anchor='middle')
    for j,(a,k,c,title) in enumerate([('R','reset','#67758b','R reset'),('S','seen','#7d44af','S own history'),('M','seen','#006799','M trained histories'),('M','novel','#ba4915','M unseen histories')]):
        if not i:label(95+208*j,369,title,15,c)
        if i and a=='R':continue
        pts=[]
        for t in (range(1,17) if i else [0,128,512,1024,2048,3072,4096]):
            if not i or a=='S':
                v=statistics.mean(float(r[k]) for r in main if r['arm']==a and int(r['t'])==(4096 if i else t))
            else:v=statistics.mean(float(r[k]) for r in ext if int(r['passes'])==t)
            u=x+392*((t-1)/15 if i else t/4096)
            pts.append(f'{u},{300-v*3.1}')
        dash='6 4' if i and a=='S' else 'none'
        g.append(f'<polyline points="{" ".join(pts)}" stroke="{c}" stroke-dasharray="{dash}" stroke-width="2.6" fill="none"/>')
label(535,166,'S at 4,096 updates (fixed reference)',12,'#7d44af')
Path('curves.svg').write_text('\n'.join(g+['</svg>'])+'\n')
