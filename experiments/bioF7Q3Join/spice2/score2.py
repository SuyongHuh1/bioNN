"""python3 score2.py [lives|rough]: plan.md의 기준으로 채점"""
import sys, json, numpy as np; from pathlib import Path
R=[json.loads(l) for l in open(Path(__file__).with_name((sys.argv[1] if len(sys.argv)>1 else 'lives')+'.jsonl'))]; c=lambda k: sum(bool(o[k]) for o in R)
print('세계',len(R)); print('1 둘 다 맞힘',sum(o['changed right'] and o['exception right'] for o in R),'(변화',c('changed right'),'예외',c('exception right'),')')
print('2 소식 직전: 변화 쪽 접점 빔',sum(not o['changed before'][1] for o in R),'예외 쪽 접점 남음',sum(o['exception before'][1] for o in R),'세기 %.2f~%.2f'%(min(o['exception before'][0] for o in R),max(o['exception before'][0] for o in R)))
E=np.array([o[w+' err'] for o in R for w in ('changed','exception')]); print('3 틀린 만큼의 오차 평균 %.3f, 하나로 가장 큰 것 %.3f'%(E[:,0].mean(),E[:,1].max())); print('4 처음 네 상황의 기억 %.1f%%'%(100*np.mean([o['base'] for o in R])))
print('동료가 소식 뒤 새 답을 말함 %.1f%%'%(100*np.mean([[x==o['u'] for x in o['changed mates']+o['exception mates']] for o in R])))
