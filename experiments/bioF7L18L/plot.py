import csv
from pathlib import Path
data=list(csv.DictReader(open('curves.csv')))
svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 365" font-family="sans-serif" fill="#162f4a"><rect width="920" height="365" fill="white"/>']
def label(x,y,t,size=14,col='#162f4a',anchor='start'):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{col}">{t}</text>')
label(22,28,'L18L    /    Exact answers (%) during B training',19)
label(510,28,'N   No bias',15,'#164b99')
label(660,28,'CN   No bias + centering',15,'#b43c0c')
for i,c in enumerate('AB'):
    x=46+i*452
    label(x,64,['A recall','B acquisition'][i],17)
    for v in range(0,61,15):
        y=286-v*3.4
        label(x-7,y+5,v,13,anchor='end')
        svg.append(f'<path d="M{x} {y}h392" stroke="#dee5ed"/>')
    for t in range(0,4097,1024):label(x+392*t/4096,308,t,13,anchor='middle')
    for a,col in [('N','#164b99'),('CN','#b43c0c')]:
        points=' '.join(f"{x+392*int(r['B_step'])/4096},{286-3.4*float(r[c])}" for r in data if r['arm']==a)
        svg.append(f'<polyline points="{points}" stroke="{col}" stroke-width="1.7" fill="none"/>')
label(460,347,'B presentations   /   4-seed means every 16 inputs',14,anchor='middle')
Path('curves.svg').write_text('\n'.join(svg+['</svg>'])+'\n')
