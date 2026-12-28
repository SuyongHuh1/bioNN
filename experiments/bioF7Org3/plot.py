import csv
from pathlib import Path
from statistics import mean
r=list(csv.DictReader(open('time.csv')))
g=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 940 395" font-family="sans-serif" fill="#152b40"><rect width="940" height="395" fill="white"/>']
def label(x,y,s,size=14,c='#152b40',anchor='start'):
    g.append(f'<text x="{x}" y="{y}" fill="{c}" font-size="{size}" text-anchor="{anchor}">{s}</text>')
label(26,30,'Org3    /    Firing differences outside the perturbed region',21)
label(26,54,'Mean over four seeds and 16 source regions    ·    Percent of 480 cells per tick')
for i,m in enumerate('WX'):
    x=52+467*i
    label(x,89,['W    Weights changed before prior scene','X    One bit flipped at scene boundary'][i],16)
    for v in range(0,13,3):
        y=305-v*16.5
        label(x-7,y+5,v,13,anchor='end')
        g.append(f'<path d="M{x} {y}h384" stroke="#d9e1e9"/>')
    for t in (0,10,20,30,40,45):label(x+384*t/45,325,t,12,anchor='middle')
    for j,(a,c,name) in enumerate([('O','#263446','Original'),('R','#8e759d','Random'),('D','#11739d','Dispersed'),('C','#c84c1a','Concentrated')]):
        if not i:label(102+200*j,378,a+'  '+name,15,c)
        points=[]
        for t in range(46):
            v=mean(float(u['H']) for u in r if u['mode']==m and u['arm']==a and int(u['t'])==t)
            points.append(f'{x+384*t/45},{305-v*16.5}')
        dash='4 3' if a=='R' else 'none'
        g.append(f'<polyline points="{" ".join(points)}" stroke="{c}" stroke-width="2.4" stroke-dasharray="{dash}" fill="none"/>')
label(470,348,'Current scene tick',14,anchor='middle')
Path('propagation.svg').write_text('\n'.join(g+['</svg>'])+'\n')
