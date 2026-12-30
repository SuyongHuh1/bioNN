import sys,subprocess,os; os.environ['FULL']='1'; import lives; lives.live(int(sys.argv[2]) if len(sys.argv)>2 else 1500000,'t.log')
S,D=lives.words('t.log'); k=K=int(sys.argv[1])   # k번째 울림 뒤에서 멈춰 상태를 본다
i=1;c=0
while c<=k:
    if S[i]>>29==1 and True:
        n=S[i]>>14&15; i+=1
        for _ in range(n): i+=1+(S[i]>>18&7)
    else: i+=1
    c+=1
open('d.hex','w').write('\n'.join('%08x'%x for x in S[:i]+[4<<29])); o=subprocess.run(['rtl/sim','d.hex'],capture_output=True,text=True).stdout.split('\n')
M=[int(l[2:],16) for l in o if l[:1]=='D']
T=lambda j,x: (('말 세포%d 맥락%d 지연%d'%(j//16,j%16//2,j%2),'세기',x>>1&127,'값',x>>8&15,'by',x>>12&15,'no',(x>>17&15) if x>>16&1 else -1) if j<144 else ('묶임 세포%d 단서%d'%((j-144)//32,(j-144)%32),x))
G=[]; c=-1
for l in open('t.log'):
    if l[0]=='E': c+=1; E=[int(y) for y in l.split()[1:]]; (c==K) and G.append(E)
    if l[0]=='N': c+=1
    if l[0] in 'BL' and c==K-1: print(l.strip())
    if l[0]=='S' and c==K: print(l.strip())
for j,(x,y) in enumerate(zip(M,G[0])):
    if x!=y: print('보드',*T(j,x),'| 기준',*T(j,y)[1:])
print(o[-2])
