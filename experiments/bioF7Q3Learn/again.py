"""등록하지 않은 되짚음: 확인에 쓴 24개의 삶을 빠른 모형으로 여덟 번 다시 산다. 소자는 같고 쓸 때의 우연만 다르다. python3 again.py"""
from confirm import *
def g(j): s,q = j; a = Analog(s,2); a.r = np.random.default_rng([s,q]); return M.live(s,a)[0].get(NAME[1],np.nan)
if __name__ == '__main__':
    with ProcessPoolExecutor(os.cpu_count()) as ex: A = np.array(list(ex.map(g,[(1360000+i,q) for i in range(24) for q in range(8)]))).reshape(24,8)
    print('옛것만 겪음: 여덟 번 저마다의 24개 평균',A.mean(0).round(1),'| 90을 넘은 삶의 수',(A >= 90).sum(0))
