"""규칙 모형으로: 줄 지우기가 비례 지우기와 같은가, 회로에서 잰 치우침을 넣어도 같은가. python3 wipe.py 첫시드"""
import sys; from pathlib import Path; H_=Path(__file__).resolve().parent; sys.path[:0]=[str(H_.parent.parent/'bioF7Q3Shock')]
from confirm import *
LINE=dict(NEW,shock=0,wipe=.5); ROUGH=dict(LINE,lr=.09,all=.0055,wipe=.45,sure_=.5,hum=.4); S={'비례 지우기':NEW,'줄 지우기':LINE,'줄 지우기, 회로의 치우침':ROUGH}
if __name__=='__main__':
    O=run(S,int(sys.argv[1]),ne=40,nl=12,nm=20,Fs=(3,6,8),dev=[d for d in DEV if d[:5] in ('FeFET','AlOx/','EpiRA')],say=False)
    for d in dict.fromkeys(k[0] for k in O):
        for n in list(S)[1:]:
            a,b=O[d,'비례 지우기'],O[d,n]; print(d[:6],n,'| '+' | '.join(f'{t} {np.mean(a[k]):.1f} → {np.mean(b[k]):.1f} ({ci_(np.array(b[k])-np.array(a[k]))})' for t,k in (('예외와 변화','예외0'),('20% 엇갈림','예외.2'),('여덟 세계','여덟'),('종류 48','종류48'),('특징 3',3),('특징 6',6),('특징 8',8))),flush=True)
