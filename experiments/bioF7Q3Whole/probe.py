"""Where it broke: is it one setting, too little time, or the shape of the circuit?"""
from battery import *
def moved(late):
    def f(s):
        x = base(s); r = x['r']; mv = {a:(x['grp'][a]+r.randrange(1,4))%4 for a in range(512) if r.random() < .3}; T = {(a,g):x['f'][mv.get(a,x['grp'][a]),g] for a,g in x['T']}; L_ = [(p[0],p[1],T[p],None) for p,_ in x['seen'] for _ in range(late)]; r.shuffle(L_); x['ep'] += L_; x['seen'] = [(p,T[p]) for p,_ in x['seen'] if p[0] in mv]; x['new'] = [(p,T[p]) for p,_ in x['new'] if p[0] in mv]; return x
    return f
for k in (1,2,4,8): SIT[f'무리를 옮긴 뒤 {k}번씩 겪음'] = moved(k)
def faces(G,times):
    def f(s): x = base(s,G=G,times=times); r = x['r']; g2 = list(x['grp']); r.shuffle(g2); T = {(a,g):x['f'][(x['grp'] if g < G//2 else g2)[a],g] for a,g in x['T']}; x['ep'] = [(a,g,T[a,g],None) for a,g,*_ in x['ep']]; x['seen'] = [(p,T[p]) for p,_ in x['seen']]; x['new'] = [(p,T[p]) for p,_ in x['new']]; return x
    return f
SIT['두 얼굴, 네 배 더 겪음'] = faces(8,(4,8,12,16)); SIT['두 얼굴, 맥락 32'] = faces(32,(1,2,3,4))
if __name__ == '__main__':
    lo,N = int(sys.argv[1]),int(sys.argv[2]); R = range(lo,lo+N)
    with ProcessPoolExecutor(2) as ex:
        print('== 듣는 창의 너비 n (기본 1)')
        for n in (1,2,3,4): print('n',n); sweep(['기준','때가 흔들림 ±2틱','때가 흔들림 ±4틱','붐빔 (1~6틱마다)'],['whole'],R,dict(n=n),ex)
        print('== 옮긴 뒤 겪는 횟수'); sweep([f'무리를 옮긴 뒤 {k}번씩 겪음' for k in (1,2,4,8)],['whole'],R,{},ex)
        print('== 단서–묶음 접점의 한 칸 (기본 .5)')
        for z in (.5,1,2): print('칸',z); sweep(['무리를 옮긴 뒤 2번씩 겪음','결과가 70:30으로 갈림'],['whole'],R,dict(mstep=z),ex)
        print('== 두 얼굴'); sweep(['맥락에 따라 무리가 다름','두 얼굴, 네 배 더 겪음','두 얼굴, 맥락 32'],['whole'],R,{},ex)
