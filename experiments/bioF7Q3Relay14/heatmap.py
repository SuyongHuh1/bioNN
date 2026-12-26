from analyze import *
rows=[]
for i in range(491000,491016):
    a=np.fromfile(f'{i}.bin','i2').reshape(-1,2,2,10,2,2,10).astype(float)
    y=a[:,:,0,:,:,0,:]-a[:,:,0,:,:,1,:]
    jac=(y[:,:,:,0]-y[:,:,:,1])/.04
    rows.append(np.sqrt(np.mean(jac**2,axis=0)))
A=np.mean(rows,axis=0)
out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 605" width="1000" height="605"><rect width="1000" height="605" fill="#f7f9fb"/>']
def label(x,y,s,size=15,color='#142b45',align='middle'):
    out.append(f'<text x="{x}" y="{y}" font-family="sans-serif" font-size="{size}" fill="{color}" text-anchor="{align}">{s}</text>')
label(35,39,"Relay14   /   입력 시각과 결과 발화의 민감도",23,align='start')
label(35,68,"충돌 문항 · 새 시드 16개 · 중앙차분 ±0.02 · 색이 진할수록 변화가 큼",16,align='start')
for k in [0,1]:
    x0=85+477*k
    label(x0+195,110,('5회 학습','40회 학습')[k],21)
    for col in range(10):
        label(x0+19+col*39,141,str(col+26))
    for row in range(10):
        y=155+row*35+(row>=5)*14
        label(x0-10,y+22,('P' if row<5 else 'B')+str(row%5+21),15,align='end')
        for col in range(10):
            v=A[k,row,col];t=np.sqrt(v/A.max())
            rgb=tuple(int(a+(b-a)*t) for a,b in zip((229,237,243),(12,73,128)))
            out.append(f'<rect x="{x0+col*39}" y="{y}" width="38" height="34" rx="3" fill="rgb{rgb}"/>')
            label(x0+19+col*39,y+22,f'{v:.1f}' if v>=.05 else '·',12,'white' if t>.55 else '#183751')
label(35,555,'행은 입력 채널과 자극 틱(P 예상, B 실제), 열은 결과 판독 틱(26~35)이다.',16,align='start')
label(35,581,'각 칸은 정답군과 반대군의 발화 수 차이에 대한 민감도 RMS의 시드 평균이다. 점은 0.05 미만이다.',15,align='start')
Path('heatmap.svg').write_text(''.join(out)+'</svg>')
print(A.shape,A.max())
