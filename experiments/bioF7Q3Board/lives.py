"""한 삶(단서 32, 맥락 8, 무리 2, 값 2)을 정수 회로로 살며 울림마다 적는다. lives(시드) -> 회로, 물음, 정답"""
import sys; argv_=sys.argv; sys.argv=['q','1500000','2','작은판']
s_=open('../bioF7Q3Fpga/fixed.py').read().split("if __name__=='__main__':\n    ex=")[0].replace("libfixed.so","libsolo.so").replace("T=TimeTable(e1+e2)","KEEP.append((m,kind,R2,odd)); HOOK[0](m); T=TimeTable(e1+e2)")
KEEP=[]; HOOK=[lambda m:None]; exec(s_); sys.argv=argv_
FX,SIDE,TG,UP=(6,8,32,4),3,16,.125; KF2.update(step=13/64,blank=1/16); L.solo(1)
L.blog.argtypes=[C.c_char_p]; L.entries.argtypes=L.implant.argtypes=[C.c_void_p,C.c_void_p]; L.most.argtypes=[C.c_void_p]
Q32=(32,8,2,2,'이상적',1,.5,0)
def live(seed,log=''):
    """회로 하나와, 넷으로 나눈 점수. log가 있으면 울림을 적는다"""
    KEEP.clear(); L.blog(log.encode()); r=go((seed,)+Q32); L.blog(b''); return KEEP[0],{n:v for (w,n),v in r.items() if w=='회로'},r
def entries(m): o=(C.c_uint*432)(); L.entries(m.m.m,o); return list(o)

def put(m,v): L.implant(m.m.m,(C.c_uint*432)(*v))
def words(log):
    """적은 것을 보드의 자극(32비트 낱말)과 기대하는 요약으로"""
    S=[3<<29]; D=[]
    for x in open(log):
        x=x.split(); k=x[0]; v=[int(y) for y in x[1:]]
        if k=='B': S.append(1<<29|v[0]|v[1]<<5|v[2]<<14)
        elif k=='L':
            S.append(v[0]|v[1]<<3|v[2]<<4|v[3]<<9|v[4]<<18)
            assert v[4]<16 and max(v[5::4].count(0),v[5::4].count(1))<=6
            for i in range(v[4]): d,lab,q,e=v[5+4*i:9+4*i]; assert lab<16; S.append(d|lab<<1|q<<5|e<<14)
        elif k=='S': D.append(v[3])
        elif k=='N': S.append(2<<29); D.append(v[1])
    S.append(4<<29); return S,D
