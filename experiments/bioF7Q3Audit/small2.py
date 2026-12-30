import sys; sys.argv=['q','x','0','1']
exec(open('audit.py').read().split("if __name__=='__main__':\n    S=")[0].replace("circuit(); L.aud(0,0,0,0); import mem","circuit(); L.aud(*AU); import mem"))
DV['Knowm']=dict(form=1,even=2,whole=1)|broad.dev('Knowm W (PCB)',verify=3,**Q)
def go(j):
    global AU; AU=j[1]; return small(j[0])
if __name__=='__main__':
    ex=ProcessPoolExecutor(1)
    for A,G,K,V in ((16,8,2,2),(24,8,2,2),(32,8,4,4)):
        for d in ('이상적','Knowm'):
            for n,au in (('그대로',(0,0,0,0)),('이름표 1비트',(0,0,0,2)),('이름표 1비트+읽기 5%',(.05,0,0,2)),('이름표 1비트+읽기 10%',(.1,0,0,2))):
                R=list(ex.map(go,[((s,A,G,K,V,d,.6),au) for s in range(1410000,1410040)])); z=[st.mean(q) for q in zip(*R)]; print(f'단서{A} 맥락{G} 무리{K} 값{V} {d} {n}: 겪은 {z[0]:.1f} 새 {z[1]:.1f} 80아래 {sum(r[1]<80 for r in R)}/40 표 {z[2]:.1f} 세포 {z[3]:.1f} 최대 {max(r[3] for r in R):.0f}',flush=True)
