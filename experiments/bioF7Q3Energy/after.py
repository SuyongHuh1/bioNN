import json,numpy as np,model as M
C=json.load(open('counts.json'));N=M.N
for w in ('사물 1536, 종류 12','사물 1536, 종류 48'):
    c=C[w]
    for t in ('busy','macro'):
        p=M.prices(t);parts,ask=M.ours(c,p);live=sum(parts.values());W=parts['쓰기'];a,b=M.digital(c,p,'무리 세 곳')
        print(w,t,'총에너지(물음 하나) 상대/우리:',M.q((a+b)/(live+ask)),'| 10배 넘는 뽑기',np.mean((a+b)/(live+ask)>10),'| 쓰기의 몫',M.q(W/(live+ask)))
        print('   쓰기가 공짜라면',M.q((a+b)/(live-W+ask)),'| 세포의 말 쓰기만 없애면',M.q((a+b)/(live-W*c['쓴 접점, 세포의 말']/c['쓴 접점']+ask)),'| 세포의 말의 몫 %.2f'%(c['쓴 접점, 세포의 말']/c['쓴 접점']))
        if t=='busy':
            for lo,hi in ((.01,.1),(.1,1),(1,10)):
                k=(p['pulse']>lo*1e-12)&(p['pulse']<=hi*1e-12);print('   펄스 %g~%g pJ: %.2f'%(lo,hi,np.median(((a+b)/(live+ask))[k])))
