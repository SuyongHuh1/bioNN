import json,sys
for i,c in enumerate(json.load(open('expect.json'))):
    o=open(f'sim{i}.txt').read().split('\n'); R=[int(l[2:],16) for l in o if l[:1]=='R']; M=[int(l[2:],16) for l in o if l[:1]=='D']; print(i,len(R),'요약 같음',R==c['D'],'상태 같음',M==c['E'],o[-2])
