"""세 가지가 고정된 사슬에서 공유 열 쓰기 이동의 항등식을 유리수로 검산한다.

실제 학습기의 시드 자료나 출력은 사용하지 않는다. 수식에 들어가는 48열과
편향을 직접 만들어 갱신한 값이 닫힌식과 같은지 확인한다.
"""
from fractions import Fraction as F
from itertools import product

S, E, P = range(3)
modes = {'native': F(0), 'move': F(1), 'reverse': F(-1), 'half': F(1, 2)}
steps = (1, 6, 24)
cases = ((S, 1), (S, -1), (E, 1), (E, -1))  # A, B, C, D
k = F(49, 8)
near, far = F(53, 4), F(57, 8)
centered, leaf = F(359, 16), F(261, 16)


def dot(x, y):
    assert len(x) == len(y) == 49
    return sum(a*b for a, b in zip(x, y))


def add(x, scalar, y):
    return tuple(a + scalar*b for a, b in zip(x, y))


def column(d):
    return F(7 if d % 4 < 2 else -7, 8)


def read(i, center):
    """본인 12열, 연결된 이웃 각각의 8열, 마지막에 편향 하나."""
    def coef(j, d):
        linked = j < 3 and center in (i, j)
        return column(d) if i == j or (d < 8 and linked) else F(0)
    return tuple(coef(j, d) for j in range(4) for d in range(12)) + (F(1),)


def shared(j):
    return tuple(column(d) if i == j and d < 8 else F(0)
                 for i in range(4) for d in range(12)) + (F(0),)


def vectors(center, a):
    r = tuple(read(i, center) for i in (S, E, P))
    u = add(r[E], a, add(shared(S), -1, shared(E)))
    sign = 1 if center == S else -1
    assert dot(r[S], r[S]) == (centered if center == S else leaf)
    assert dot(r[E], r[E]) == (leaf if center == S else centered)
    assert dot(r[S], r[E]) == near
    assert dot(r[P], r[S]) == (near if center == S else far)
    assert dot(r[P], r[E]) == (far if center == S else near)
    assert dot(r[S], u) == dot(r[S], r[E])
    assert dot(r[E], u) == dot(r[E], r[E])
    assert dot(r[P], u) == dot(r[P], r[E]) + sign*a*k
    assert u[-1] == 1 and sum(map(abs, u)) == sum(map(abs, r[E]))
    assert dot(u, u) == dot(r[E], r[E]) + 2*k*a*a
    assert sum(x != 0 for x in u[:-1]) == (20 if center == S else 28) - 8*(abs(a) == 1)
    return r, u


def closed(center, target, a, n):
    """처음의 새−옛 전위는 −1이고 최초 S의 목표는 +1이다."""
    sign = 1 if center == S else -1
    ss, ee = (centered, leaf) if center == S else (leaf, centered)
    ps, pe = (near, far) if center == S else (far, near)
    s0, e0, p0 = (-1 + K/16 for K in (ss, near, ps))
    factor = (target-e0)*(1 - (1-ee/32)**n)/ee
    displacement = sign*a*k*(target-e0)/32
    return s0 + near*factor, e0 + ee*factor, p0 + pe*factor + displacement


def verify(center, target, a):
    r, redirected = vectors(center, a)
    # 편향을 포함한 단자별 가중치. 기저항을 공통으로 0으로 둔 동등한 표현.
    new = (F(0),)*49
    old = (F(0),)*48 + (F(1),)

    def observe(i, y, w):
        nonlocal new, old
        new = add(new, (int(y == 1) - dot(r[i], new))/32, w)
        old = add(old, (int(y == -1) - dot(r[i], old))/32, w)

    observe(S, 1, r[S])
    correction = None
    for n in range(1, max(steps)+1):
        observe(E, target, redirected if n == 1 else r[E])
        assert tuple(x+y for x, y in zip(new, old)) == (F(0),)*48 + (F(1),)
        values = tuple(dot(v, new)-dot(v, old) for v in r)
        assert values == closed(center, target, a, n)
        base = closed(center, target, F(0), n)
        assert values[:2] == base[:2]
        if n == 1:
            correction = values[P]-base[P]
        assert values[P]-base[P] == correction


def main():
    for center, target, a in product((S, E), (1, -1), modes.values()):
        verify(center, target, a)
    print('49성분 갱신과 닫힌식 일치. 두 사슬, 두 기호, 네 쓰기에서 E 1~24회 확인.')
    print('E 횟수 | 쓰기 | P 마진 A B C D | 공통−예외 효과의 사슬 간 차이')
    for n in steps:
        for name, a in modes.items():
            vals = [closed(center, y, a, n) for center, y in cases]
            p = [row[P] for row in vals]
            pattern = [v > 0 for v in p]
            assert all(v != 0 for v in p)
            assert vals[3][S] < 0
            assert (vals[1][S] > 0) == (n == 1)
            effect = p[0]-p[1]-p[2]+p[3]
            if n == 1:
                assert effect == (2*a-1)*F(49, 128)
            if name == 'move' or (n == 1 and name in ('native', 'half')):
                assert pattern == [True, False, False, False]
            if n > 1 and name == 'half':
                assert effect > 0 and p[2] > 0
            print(n, name, *(f'{float(v):+.6f}' for v in p), f'{float(effect):+.6f}')
        print('모든 쓰기에서 S 마진 B D', *(f'{float(vals[i][S]):+.6f}' for i in (1, 3)))


if __name__ == '__main__':
    main()
