"""order_effect/math.md의 항등식과 반례를 유리수로 확인한다. 실험 자료 불필요."""
from fractions import Fraction as F
from itertools import product

a, decay, t = F(1, 32), F(2047, 2048), F(1, 16)
S, E, P = range(3)
cells = list(product(range(2), repeat=2))
SE = (S, E)


def mixed(x):
    return x[1, 1] - x[1, 0] - x[0, 1] + x[0, 0]


def mask(i, graph, own=False):
    # 접점별 읽기 또는 쓰기 벡터. 마지막 열은 편향이다.
    def column(j, k):
        width = 12 if i == j else 8 if not own and tuple(sorted((i, j))) in graph else 0
        return F(7 if k % 4 < 2 else -7, 8) if k < width else F(0)
    return [column(j, k) for j in range(4) for k in range(12)] + [F(1)]


def dot(x, y):
    assert len(x) == len(y)
    return sum(u*v for u, v in zip(x, y))


def add(x, c, y):
    return [u + c*v for u, v in zip(x, y)]


def score(L, H, s, e):
    # L은 E, H는 S가 직전에 같은 가지를 방문한 뒤의 간격.
    if L >= 3 and H >= 3:
        return 4*s*e - (1+t)*(s+e)
    if L >= 3:
        return 2*e*(2*s-1-t)
    if H >= 3:
        return 2*s*(2*e-1-t)
    return F(0)


def edge_check():
    for L, H in product(range(1, 7), repeat=2):
        if max(L, H) < 3 or abs(L-1-H) > 2:
            continue
        for w in ((-4, -4), (4, 4), (-1, 1)):
            value = {(s, e): decay*w[s] + score(L, H, s, e) for s, e in cells}
            bit = {(s, e): decay*w[s] + score(L, H, 0, e) for s, e in cells}
            assert mixed(value) == 4 and mixed(bit) == 0
            if w[0] == w[1]:
                assert all((v > 0) == (w[0] > 0) for v in value.values())
    # S–E 한 변을 바꿔도 다른 두 가지의 읽기 벡터는 그대로다.
    others = [(i, j) for i in range(4) for j in range(i+1, 4) if (i, j) != SE]
    for flags in product((0, 1), repeat=len(others)):
        g = {edge for edge, f in zip(others, flags) if f}
        for i in range(4):
            assert (mask(i, g) != mask(i, g | {SE})) == (i in SE)
    print('결합 이중차 live=4, bit=0. S–E 개폐로 바뀔 수 있는 읽기 가지는 S와 E뿐.')


def stages(own):
    # 단계 분해용 임의의 유리수 벡터. 평균 갱신 때 P 판독 가지를 2에서 0으로 둔다.
    pre, write, shift, link, final, closed = ({} for _ in range(6))
    for s, e in cells:
        g = {(S, P), (E, P)}
        if s:
            g.add(SE)
        h = g - {SE}
        if decay*(2*s-1) + score(3, 3, s, e) > 0:
            h.add(SE)
        p, q, r = mask(P, g), mask(S, g), mask(S, h)
        u = mask(E, g, own)
        z = [F(k % 5 - 2 + s, 8) for k in range(49)]
        pulse = a*(2*e-1-dot(mask(E, g), z))
        post = add(z, pulse, u)
        assert post[12*E+8]-z[12*E+8] == F(7, 8)*pulse
        pre[s, e], final[s, e] = dot(p, z), dot(r, post)
        write[s, e] = pulse*dot(p, u)
        shift[s, e] = dot(add(q, -1, p), post)
        link[s, e] = dot(add(r, -1, q), post)
        if e == 0:
            closed[s] = post, r, dot(p, u), dot(q, u)
        else:
            z0, r0, k, l = closed[s]
            closed[s] = (2*a*k, 2*a*(l-k), dot(add(r, -1, r0), z0) + 2*a*(dot(r, u)-l))
    assert mixed(pre) == 0
    parts = [mixed(v) for v in (write, shift, link)]
    assert parts == add(closed[1], -1, closed[0])
    assert sum(parts) == mixed(final) and parts[-1] != 0
    print('self' if own else 'native', '단계 분해 예시 write, shift, link, J', *parts, mixed(final))


def fixed(center, own):
    g = {SE, (center, P)}
    R = [mask(i, g) for i in range(3)]
    U = [mask(i, g, own) for i in (S, E)]
    K = [[dot(r, u) for u in U] for r in R]
    pulse, d = {}, {}
    for s, e in cells:
        # 처음 S 전위 0, E 전위 1. E가 새 답일 때 쓰기 부호가 뒤집힌다.
        x = 1 + a*(2*s-1)*K[E][S]
        pulse[s, e] = a*(2*e-1-x)
        d[s, e] = dot(R[P], [pulse[s, e]*v for v in U[E]])
    for e in (0, 1):
        assert pulse[1, e]-pulse[0, e] == -2*a*a*K[E][S]
    assert pulse[1, 1]-pulse[0, 1] == (F(-57, 4096) if own else F(-53, 2048))
    assert pulse[0, 1] > 0 > pulse[1, 1] and mixed(d) == mixed(pulse) == 0

    # 고정 연산의 합성. 각 행은 초기 전위 0일 때 목표 y_S, y_E의 계수다.
    def coeff(word):
        m = [[F(0), F(0)] for _ in R]
        for ch in word:
            i = 'SE'.index(ch)
            delta = [int(i == j)-m[i][j] for j in (S, E)]
            m = [add(row, a*K[j][i], delta) for j, row in enumerate(m)]
        return m[P]

    diff = add(coeff('SE'), -1, coeff('ES'))
    assert diff == [-a*a*K[P][E]*K[E][S], a*a*K[P][S]*K[S][E]]
    alt, block = coeff('SE'*6), coeff('S'*5+'E'*5+'SE')
    assert dot(alt, [1, -1]) != dot(block, [1, -1])
    for row in (alt, block):
        assert mixed({(s, e): dot(row, [2*s-1, 2*e-1]) for s, e in cells}) == 0
    print('self' if own else 'native', 'SE'[center], '중심, 쓰기 이동',
          pulse[1, 1]-pulse[0, 1], 'J=0, (1,0)에서 alt와 block의 P 전위가 다름')


if __name__ == '__main__':
    edge_check()
    for own in (False, True):
        stages(own)
        for center in (S, E):
            fixed(center, own)
