"""Run after report.py. Plot seed means at measured checkpoints only."""
import csv
from pathlib import Path
out=[]
def add(s):out.append(s)
def label(x,y,s,size=14,color='#21334a',anchor='start'):
    add(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{color}">{s}</text>')
add('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 612" font-family="sans-serif"><rect width="1080" height="612" fill="white"/>')
label(30,36,'L18K   /   Recall during B training',24)
label(30,61,'Reset between scenes   ·   PG = 0.001   ·   Uncapped   ·   Mean of four seeds   ·   Exact answers (%)',15)
series=[('afterA','A recall','#135ca1'),('learnB','B after A','#c44719'),('onlyB','B alone','#596779')]
for i,(_,name,c) in enumerate(series):label(612+138*i,36,name,17,c)
for i,r in enumerate(list(csv.DictReader(open('means.csv')))[:6]):
    assert r['cap']=='0' and r['pg']=='1'
    x=46+354*(i%3);y=110+244*(i//3)
    label(x,y-12,r['arm'],19)
    for v in range(0,101,25):
        h=y+170-1.7*v
        label(x-6,h+4,v,12,'#536980','end')
        add(f'<path d="M{x} {h}h288" stroke="#dce4ee"/>')
    for t in (0,1024,2048,3072,4096):label(x+t*288/4096,y+190,t,12,'#536980','middle')
    for k,name,c in series[::-1]:
        pts=[(x+t*288/4096,y+170-float(r[k+str(t)])*1.7) for t in (0,128,512,1024,2048,3072,4096)]
        points=' '.join(f'{a},{b}' for a,b in pts)
        dash='6 4' if k=='onlyB' else 'none'
        add(f'<polyline points="{points}" fill="none" stroke="{c}" stroke-width="2.5" stroke-dasharray="{dash}"/>')
        for a,b in pts:add(f'<circle cx="{a}" cy="{b}" r="3" fill="{c}"/>')
label(540,591,'B presentations',16,anchor='middle')
add('</svg>')
Path('curves.svg').write_text('\n'.join(out)+'\n')
