import sys, subprocess, lives
seeds=range(int(sys.argv[1]),int(sys.argv[1])+int(sys.argv[2])); bad=0
for s in seeds:
    k,r,_=lives.live(s,'t.log'); S,D=lives.words('t.log'); open('t.hex','w').write('\n'.join('%08x'%x for x in S)); o=subprocess.run(['rtl/sim','t.hex'],capture_output=True,text=True).stdout.split('\n')
    R=[int(l[2:],16) for l in o if l[:1]=='R']; M=[int(l[2:],16) for l in o if l[:1]=='D']; f=next((i for i,(a,b) in enumerate(zip(R,D)) if a!=b),None)
    print(s,'울림과 쉼',len(D),len(R),'처음 다른 곳',f,'마지막 상태 같음',M==lives.entries(k[0]),'이름표 최대',lives.L.most(k[0].m.m),'자극',len(S),o[-2],flush=True)
