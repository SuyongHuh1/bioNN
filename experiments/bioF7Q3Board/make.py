"""보드로 보낼 자극을 만든다: python3 make.py 첫시드 개수 -> quartus/stim*.mif, expect.json(보드에는 보내지 않는다)"""
import sys, json, lives
lo,n=int(sys.argv[1]),int(sys.argv[2]); I=[]; cur=None
for s in range(lo,lo+n):
    k,r,_=lives.live(s,'t.log'); S,D=lives.words('t.log'); assert lives.L.most(k[0].m.m)<16
    if cur is None or len(cur['S'])+len(S)>98300 or len(cur['seeds'])==9: cur=dict(S=[],D=[],E=[],seeds=[]); I.append(cur)
    cur['S']+=S; cur['D']+=D; cur['E']+=lives.entries(k[0]); cur['seeds'].append(s)
for i,c in enumerate(I):
    open(f'quartus/stim{i}.mif','w').write('WIDTH=32;\nDEPTH=98304;\nADDRESS_RADIX=UNS;\nDATA_RADIX=HEX;\nCONTENT BEGIN\n'+''.join(f'{a}:{x:08X};\n' for a,x in enumerate(c['S']))+f"[{len(c['S'])}..98303]:00000000;\nEND;\n"); open(f'stim{i}.hex','w').write('\n'.join('%08x'%x for x in c['S']))
json.dump([{k:v for k,v in c.items() if k!='S'}|{'n':len(c['S'])} for c in I],open('expect.json','w')); print([(len(c['S']),len(c['D']),c['seeds'][0]) for c in I])
