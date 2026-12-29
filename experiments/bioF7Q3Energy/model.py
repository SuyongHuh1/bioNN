"""What one experience and one question cost, here and in an ordinary memory with search. counts.json comes from count.py. Every price is a range (log-uniform); sources in plan.md. python3 model.py counts.json"""
import json, sys, numpy as np
N = 20000; r = np.random.default_rng(0); U = lambda lo,hi: np.exp(r.uniform(np.log(lo),np.log(hi),N)); fJ,pJ,nJ = 1e-15,1e-12,1e-9
VB,DB = 3,8      # a value with its valid bit; a date
def prices(tech):
    """busy: digital in SRAM, our contacts at what single devices were reported to cost. macro: both in one measured RRAM macro (40 nm)."""
    R,V,tick = 81e3,U(.1,.2),U(2e-9,10e-9); p = dict(op=U(5,30)*fJ,cell=U(30,300)*fJ,line=U(10,200)*fJ,flow=V*V/R*tick*U(1,2))
    if tech == 'busy': return {**p,'rd':U(8.4,68)*fJ,'wr':U(8.4,68)*fJ,'put':None,'pulse':U(.01,10)*pJ,'look':U(30,1000)*fJ}
    return {**p,'rd':U(1,1.1)*pJ,'wr':U(.4,.41)*nJ,'put':U(.4,.41)*nJ,'pulse':None,'look':U(1,6)*pJ}
def ours(c, p):
    w = c['쓴 접점']*p['put'] if p['put'] is not None else c['펄스']*p['pulse']
    parts = dict(쓰기=w,세포의_비교기=c['닿은 세포']*p['cell'],줄=c['구동한 줄']*p['line'],접점의_전류=c['접점 틱']*p['flow']); return parts,c['물음 항목']*p['look']+c['물음 줄']*p['line']
def digital(c, p, way):
    """energy for one experience, for one question. rows are kept dense, so a row costs all its contexts"""
    row = c['맥락']*VB; per = row/c['단서마다 겪은 맥락']; ent = lambda n: n*(per*p['rd']+p['op']); top = 20*(VB+DB)*p['rd']; keep = (VB+DB)*p['wr']
    if way == '모두와 견줌': return keep,ent(c['검색 항목, 모두'])+top
    if way == '무리 세 곳': return keep+ent(c['정리 항목, 무리']),ent(c['검색 항목, 세 곳'])+top
    if way == '무리 한 곳': return keep+ent(c['정리 항목, 무리']),ent(c['검색 항목, 한 곳'])+top
    if way == '우리 규칙을 디지털로': return c['흐른 것']*(20*p['rd']+p['op'])+c['쓴 접점']*6*p['wr'],c['물음 항목']*(20*p['rd']+p['op'])
q = lambda x: '%.3g [%.2g, %.2g]' % tuple(np.percentile(x,[50,5,95]))
if __name__ == '__main__':
    C = json.load(open(sys.argv[1]))
    for w,c in C.items():
        for tech in ('busy','macro'):
            p = prices(tech); parts,ask = ours(c,p); live = sum(parts.values()); print(f'\n== {w} | {tech} | 우리: 경험 하나 {q(live/pJ)} pJ, 물음 하나 {q(ask/pJ)} pJ | '+', '.join(f'{k} {np.median(v)/pJ:.3g}' for k,v in parts.items()))
            for way in ('모두와 견줌','무리 세 곳','무리 한 곳','우리 규칙을 디지털로'):
                a,b = digital(c,p,way); print(f'  {way:14s} 경험 {q(a/pJ)} 물음 {q(b/pJ)} pJ | 상대/우리: 물음만 {q(b/ask)}, 경험 하나에 물음 '+', '.join(f'{k}: {q((a+k*b)/(live+k*ask))}' for k in (.1,1,10,100)))
        p = prices('busy'); parts,ask = ours(c,p); live = sum(parts.values()); a,b = digital(c,p,'무리 세 곳'); bits = c['경험']*(VB+DB+1); leak = bits*U(1,100)*1e-12
        print(f'  드물게 쓸 때(경험과 물음이 하나씩, 초당 몇 번), SRAM이 지키는 전력 {q(leak/1e-6)} µW | 상대/우리: '+', '.join(f'{f}번 {q((leak+f*(a+b))/(f*(live+ask)))}' for f in (1,100,1e4,1e6)))
