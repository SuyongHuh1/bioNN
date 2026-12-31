"""lives.jsonl을 plan.md의 기준으로 채점한다."""
import json, numpy as np; from pathlib import Path
R=[json.loads(l) for l in open(Path(__file__).with_name('lives.jsonl'))]; n=len(R); c=lambda k: sum(bool(o[k]) for o in R); both=lambda p: sum(o[p+'changed right'] and o[p+'exception right'] for o in R)
print('세계',n); print('1 둘 다 맞힘',both(''),'(변화',c('changed right'),'예외',c('exception right'),')')
print('2 소식 직전: 변화 쪽 접점 빔',sum(o['changed before'][0]==0 for o in R),'예외 쪽 접점 남음',sum(o['exception before'][0]>.2 for o in R),'세기 %.2f~%.2f'%(min(o['exception before'][0] for o in R),max(o['exception before'][0] for o in R)))
print('3 비우지 못하게 하면 변화를 맞힘',c('never lets go right')); print('4 확률로 쓰기를 빼면 둘 다 맞힘',both('no chance '),'(변화',c('no chance changed right'),'예외',c('no chance exception right'),')')
E=np.array([o[w+' err'] for o in R for w in ('changed','exception')]); print('5 틀린 만큼의 오차 평균 %.3f, 세계 평균 가운데 가장 큰 것 %.3f, 하나로 가장 큰 것 %.3f'%(E[:,0].mean(),E[:,0].max(),E[:,1].max()))
print('6 처음 네 상황의 기억 %.1f%%, 확률로 쓰기 없이 %.1f%%'%(100*np.mean([o['base'] for o in R]),100*np.mean([o['base1'] for o in R])))
print('동료가 소식 뒤 새 답을 말함: %.1f%%'%(100*np.mean([[x==o['u'] for x in o['changed mates']+o['exception mates']] for o in R])))
N={k:sum(o['changed n'][k]+o['exception n'][k] for o in R) for k in R[0]['changed n']}; print('SPICE로 푼 횟수(바탕은 두 번 셈)',N)
