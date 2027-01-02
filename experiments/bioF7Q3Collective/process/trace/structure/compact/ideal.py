"""Exact ideal checks. No fitted data, random trials or external packages."""
from fractions import Fraction as F
from itertools import combinations, product

V = range(4)
S, E, P = 0, 1, 2
OLD, NEW = 0, 1
CASES = (("A", S, NEW), ("B", S, OLD), ("C", E, NEW), ("D", E, OLD))
GAINS = ((F(9, 16), F(15, 64)), (F(7, 16), F(0)), (F(9, 16), F(0)))
EDGES = tuple(combinations(V, 2))


def linked(edges, i, j):
    return i == j or (min(i, j), max(i, j)) in edges


def sign(r):
    return 1 if r % 4 < 2 else -1


def margin(scores):
    return scores[NEW] - scores[OLD]


class Compare:
    """Three representations, all initialized to the old symbol at each branch.

    R has the original 4 x 49 columns (including the output bias).
    X stores the 4 current branch scores per output, without the old graph.
    D stores each score minus output zero at the same branch.
    """
    def __init__(self, a, b):
        self.b, self.c, self.s = b, 1-a, a-b
        self.R = [[F(0)]*49 for _ in V]
        self.X = [[F(v == OLD) for v in V] for _ in V]
        self.D = [[F(-1)]*3 for _ in V]
        self.last = [OLD]*4
        self.prev = None
        self.mark = False
        self.moves = 0

    def read(self, edges):
        # Sum signed logical columns, then route according to the present graph.
        ans = [[F(v == OLD) for v in V] for _ in V]
        for v, row in enumerate(self.R):
            shared = [F(7, 8)*sum(sign(r)*row[12*i+r] for r in range(8)) for i in V]
            for j in V:
                local = F(7, 8)*sum(sign(r)*row[12*j+r] for r in range(8, 12))
                ans[j][v] += row[-1]+local+sum(shared[i] for i in V if linked(edges, i, j))
        return ans

    def visit(self, edges, i, obs):
        p = self.prev
        move = (self.mark and p != i and linked(edges, p, i)
                and self.last[p] != self.last[i])
        k = p if move else i
        self.moves += int(move)
        before = self.read(edges)
        assert before == self.X
        # Same pre-write state at all outputs. The gate uses no current target.
        for v, row in enumerate(self.R):
            err = int(v == obs)-before[i][v]
            if err:
                for r in range(8, 12):
                    row[12*i+r] += sign(r)*self.c*err/F(7, 2)
                for r in range(8):
                    row[12*k+r] += sign(r)*self.s*err/7
                row[-1] += self.b*err
        xerr = [int(v == obs)-self.X[i][v] for v in V]
        derr = [int(v == obs)-int(OLD == obs)-self.D[i][v-1] for v in (1, 2, 3)]
        for j in V:
            g = self.b+self.c*(j == i)+self.s*linked(edges, j, k)
            for v in V:
                self.X[j][v] += g*xerr[v]
            for v in range(3):
                self.D[j][v] += g*derr[v]
        self.mark = (p == i and self.mark) or obs != self.last[i]
        self.last[i], self.prev = obs, i
        after = self.read(edges)
        assert after == self.X
        for j in V:
            assert self.D[j] == [after[j][v]-after[j][OLD] for v in (1, 2, 3)]
            assert sum(after[j]) == 1
        assert after[i][obs] == 1
        return tuple(map(margin, after))


def chain(a, b):
    for name, mid, target in CASES:
        edges = tuple(e for e in EDGES if mid in e and e[1] <= P)
        t, z = (a, b) if mid == S else (b, a)
        r = 2*(target-a)
        p0 = 2*t-1
        p1 = p0+t*r
        p2 = p1-a*t*r
        limit = p2+a*a*r*(z-a*t)/(1-a*a)
        want = 1 if name == "A" else -1
        floor = min(want*x for x in (p1, p2, limit))
        fails = b == 0 and a == F(9, 16) and name == "B"
        assert (floor < 0) == fails and floor != 0
        first_bad = None
        m = Compare(a, b)
        for _ in range(3):
            assert m.visit(edges, S, NEW)[:3] == (1, 2*a-1, p0)
        # n counts switches after the S run. Repeating a symbol adds zero.
        for n in range(1, 49):
            i = E if n%2 else S
            y = target if i == E else NEW
            exact = limit+((p1 if n%2 else p2)-limit)*a**(2*((n-1)//2))
            for _ in range(1+n%3):
                xs, xe, xp, _ = m.visit(edges, i, y)
                assert xp == exact and want*xp >= floor
                assert min(xs, (2*target-1)*xe) >= 1-2*a*a > 0
                if want*xp <= 0 and first_bad is None:
                    first_bad = n
        assert m.moves == 1 and (first_bad is not None) == fails
        print(name, "P0 P1 P2 limit", p0, p1, p2, limit,
              "signed infimum", floor, "first error at switch", first_bad)
    print("direct and relative scores match logical columns at all fixed-chain checks")


def psd(M):
    """Rational semidefinite test including exact zero pivots."""
    while M:
        d = M[0][0]
        assert d >= 0
        if not d:
            assert not any(M[0])
            M = [row[1:] for row in M[1:]]
        else:
            M = [[row[j]-row[0]*M[0][j]/d for j in range(1, len(M))]
                 for row in M[1:]]


def spectrum(a, b):
    # Only ordinary updates. K_jj = 1, K_ij = a on edges and b otherwise.
    bound = 1-2*a+b
    cycle = ((0, 1), (0, 3), (1, 2), (2, 3))
    v = (1, -1, 1, -1)
    hit = False
    for mask in product((0, 1), repeat=6):
        edges = tuple(e for e, use in zip(EDGES, mask) if use)
        matrix = [[1-bound if i == j else a if linked(edges, i, j) else b
                   for j in V] for i in V]
        psd(matrix)
        if edges == cycle:
            assert all(sum(row[j]*v[j] for j in V) == 0 for row in matrix)
            hit = True
    assert hit
    print("64 fixed graphs, minimum eigenvalue attained on square", bound,
          "square uniform-visit mean residual factor", 1-bound/4)


def toggle(a, b):
    # No new observation. Only the 0--1 edge opens. The projection cannot
    # reconstruct past membership changes from its current branch scores.
    m = Compare(a, b)
    m.visit((), 0, NEW)
    latent = margin(m.read(((0, 1),))[1])
    frozen = margin(m.X[1])
    assert frozen == 2*b-1 and latent == 2*a-1
    assert latent-frozen == 2*(a-b) > 0
    print("open 0--1, branch 1 margin, latent", latent, "frozen", frozen,
          "gap", latent-frozen, "sign flip", latent*frozen < 0)


if __name__ == "__main__":
    for a, b in GAINS:
        print("a b", a, b)
        chain(a, b)
        spectrum(a, b)
        toggle(a, b)
