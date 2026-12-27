import csv,statistics
from pathlib import Path
rows=list(csv.DictReader(open('time.csv')))
g=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 535" font-family="sans-serif"><rect width="880" height="535" fill="white"/>']
def label(x,y,t,size=14,col='#152c46',anchor='start'):
    g.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{col}">{t}</text>')
label(35,30,'L18M    /    Current cue and prior scene',22)
label(35,54,'504 non-input cells   ·   Mean of four seeds   ·   No reset after one preceding scene')
def X(t):return 70+16.8*(t+.5)
for a,b,title in [(0,4,'Cue'),(4,28,'Common input'),(28,34,'Suffix'),(34,46,'Free')]:
    label(X((a+b-1)/2),82,title,13,anchor='middle')
    if a in (4,34):g.append(f'<rect x="{X(a-.5)}" y="94" width="{(b-a)*16.8}" height="360" fill="#f0f5fa"/>')
for y0,step,scale in [(272,5,11),(428,10,3)]:
    for v in (range(0,16,5) if step==5 else range(-10,41,10)):
        y=y0-v*scale
        label(62,y+4,str(v)+'%',12,anchor='end')
        g.append(f'<path d="M70 {y}H843" stroke="#c7d1db"/>')
for k,c,title,x in [('H','#cc5217','H   Prior scene',80),('P','#8054a6','P   Prior cue',282),('D','#075cb3','D   Current cue',455),('ratio','#11705f','G/D   Coherence',659)]:
    label(x,518,title,15,c)
    pts=[]
    for t in range(46):
        r=[v for v in rows if v['tick']==str(t)]
        if k=='ratio' and not t:continue
        v=statistics.mean(float(u[k]) if k!='ratio' else float(u['G'])/float(u['D']) for u in r)
        y=428-300*v if k=='ratio' else 272-1100*v
        assert y>85
        pts.append(f'{X(t)},{y}')
    dash='5 3' if k=='P' else 'none'
    g.append(f'<polyline points="{" ".join(pts)}" stroke="{c}" stroke-dasharray="{dash}" stroke-width="2.5" fill="none"/>')
for t in [0,4,10,16,22,27,33,39,45]:label(X(t),477,t,13,anchor='middle')
label(460,493,'Tick',13,anchor='middle')
Path('curves.svg').write_text('\n'.join(g+['</svg>'])+'\n')
