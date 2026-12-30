"""보드에서 읽은 것을 기준과 견주고, 보드의 마지막 상태를 심어 묻는다: python3 score.py 폴더(beat*.mif, last*.mif, run.log)"""
import sys, json, re, lives, statistics as st
def mif(f,n):
    o=[0]*n
    for l in open(f):
        if m:=re.match(r'\s*\[(\w+)\.\.(\w+)\]\s*:\s*(\w+)',l):
            for a in range(int(m[1],AR),int(m[2],AR)+1):
                if a<n: o[a]=int(m[3],DR)
        elif m:=re.match(r'\s*(\w+)\s*:\s*([\w ]+);',l):
            for i,x in enumerate(m[2].split()):
                if int(m[1],AR)+i<n: o[int(m[1],AR)+i]=int(x,DR)
        elif 'ADDRESS_RADIX' in l: AR={'UNS':10,'HEX':16,'BIN':2}[re.search(r'= *(\w+)',l)[1]]
        elif 'DATA_RADIX' in l: DR={'UNS':10,'HEX':16,'BIN':2}[re.search(r'= *(\w+)',l)[1]]
    return o
d=sys.argv[1]; bad=tot=sb=0; T={'기준':[], '보드':[], '비운 것':[]}; P={}
for l in open(d+'/run.log'):
    if l.startswith('PROBE'): _,k,b=l.split(); P[int(k)]=(int(b[0]),int(b[1:33],2),int(b[33:65],2),int(b[65:97],2))
for k,c in enumerate(json.load(open('expect.json'))):
    R=mif(f'{d}/beat{k}.mif',len(c['D'])); M=mif(f'{d}/last{k}.mif',len(c['E'])); x=sum(a!=b for a,b in zip(R,c['D'])); y=sum(a!=b for a,b in zip(M,c['E'])); bad+=x; tot+=len(R); sb+=y
    print(f"묶음 {k}: 울림과 쉼 {len(R)} 다른 곳 {x} | 마지막 상태 {len(M)}칸 다른 곳 {y} | 끝남·클록·울림·첫 답 {P[k]}",flush=True)
    for i,s in enumerate(c['seeds']):
        for n,v in (('기준',None),('보드',M[432*i:432*i+432]),('비운 것',[0]*432)):
            lives.HOOK[0]=(lambda m,v=v:lives.put(m,v)) if v else (lambda m:None); T[n].append(lives.live(s,'t.log')[1])      # 적으면서 살아야 이름표가 같은 차례로 붙는다
print('모두',tot,'다른 곳',bad,'상태 다른 곳',sb)
for n,z in T.items(): print(n,' | '.join(f"{q} {st.mean(r[q] for r in z if q in r):.1f}" for q in ('들음','옛것만 겪음','한 번도 안 겪음','안 바뀐 칸')))
