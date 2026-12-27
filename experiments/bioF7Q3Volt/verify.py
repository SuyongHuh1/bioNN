"""The circuit's currents against plain matrix algebra, healthy circuits against the auditor, and when each thing may happen."""
from run import *; from order import trace, KIND
worst = 0; n = 0; bad = []; O = Counter()
for A,G,K,rule,width,exc in [(128,8,4,'rule',32,.1),(48,8,48,'none',32,0),(32,32,4,'rule',32,0),(96,8,4,'mix',32,0)]:
    X = world(3,A,G,K,.6,rule,exc=exc); m = Local(A,G,width,3); live([m],X,3,lambda i: (m.nap(1) if i % 2 else None, bad.extend(audit(m))))
    o,w = m.look(); R = A+m.NQ; S = np.zeros((R,32*width),bool); ctx = np.full(32*width,-1)
    for x,s in zip(o,w): b = 2*x[1]+x[2]; S[x[0],b] = s > (4 if x[0] < A else 8); ctx[b] = x[3]
    C_ = np.zeros((32*width,G),bool); C_[np.flatnonzero(ctx >= 0),ctx[ctx >= 0]] = True; own = np.array([L.member(m.m,a) for a in range(A)])
    for a in range(A):
        up = S[a]; g = up@C_; push = S.astype(int)@up.astype(int); pull = S.astype(int)@((C_@g)&~up).astype(int); I = push-2*pull                      # S S^T e_a, minus twice the same contexts on other pairs
        I[push == 0] = 0; I[a] = 0; I[:A][own >= 0] = 0; buf = np.zeros(R,np.float32); h = L.probe(m.m,a,buf.ctypes.data); q = np.abs(buf-I)[push > 0]; q = q[~(((np.flatnonzero(push > 0) < A)) & (np.append(own,[-1]*m.NQ)[push > 0] >= 0))] if len(q) else q; worst = max(worst,float(q.max()) if len(q) else 0); n += len(q)
    for a in range(A):
        T = trace(m,a); seen = Counter()
        for t,k,x,y in T:
            if k == '빈 묶음이 켜짐': O['빈 묶음 앞에 다른 단서가 켜졌다' if seen['단서가 켜짐'] else '빈 묶음이 먼저'] += 1
            if k == '묶음에 쌍이 이어짐': O['쌍이 이어지기 앞에 다른 단서가 켜졌다' if seen['단서가 켜짐'] else '쌍이 먼저'] += 1
            if k == '제 접점을 놓음': O['놓기 앞에 묶음이 켜졌다' if seen['묶음이 켜짐'] else '놓기가 먼저'] += 1
            if k == '옮김': O['옮기기 앞에 그 묶음이 두 번 켜졌다' if seen['q',y] >= 1 else '한 번에 옮김'] += 1
            if k in ('묶음이 켜짐','빈 묶음이 켜짐'): seen['q',x] += 1
            seen[k] += 1
    bad += audit(m)
print('검수',bad or '통과'); print(f'전류를 행렬로 다시 계산: {n}개, 가장 큰 차이 {worst:.6f}'); print('차례',dict(O))
