"""Directly check the compressed equations in sections 6 and 7 of the note."""
from itertools import product
from pathlib import Path

root = Path(__file__).resolve().parent
if not __debug__:
    raise RuntimeError('Enable Python assertions.')
words = [[{'+':1, '-':-1}[c] for c in row]
         for row in (root/'core.txt').read_text().splitlines()]
assert len(words) == 4 and all(len(w) == 858 for w in words)
sites = list(product(range(6), range(13)))
position = {(t % 6, t % 11, t % 13): t for t in range(858)}
L, F, V = {}, {}, {}
squares = {x*x % 11 for x in range(1, 11)}
for i, w in enumerate(words):
    for j, z in sites:
        values = [w[position[j, y, z]] for y in range(11)]
        a, b, c = values[:3]
        assert all(values[y] == (b if y in squares else c) for y in range(1, 11))
        B = (b+c)//2
        L[i,j,z] = sum(values)
        F[i,j,z] = a-B
        V[i,j,z] = (b-c)//2
        assert all(w[position[j, y, z]] == w[position[j, y, 3*z % 13]] for y in range(11))

assert sum(abs(L[i,j,z]) == 1 for i in range(4) for j in range(6)
           for z in (0,1,2,4,8)) == 107
table = [[L[i,j,z] for z in (0,1,2,4,8)] for i in range(4) for j in range(6)]
assert table == [list(map(int, row.split())) for row in (root/'projection.txt').read_text().splitlines()]


def corr(X, Y, h, q):
    return sum(X[i,j,z]*Y[i,(j+h)%6,(z+q)%13] for i in range(4) for j,z in sites)


O, Q = {}, {}
for h, q in sites:
    assert corr(L, L, h, q) == (44 if h else -220 if q else 3232)
    O[h,q] = corr(F,V,h,q)-corr(V,F,h,q)
    Q[h,q] = corr(F,F,h,q)+11*corr(V,V,h,q)-3452*(h == q == 0)
assert not any(O.values()) and not any(Q.values())
M = [[sum(w[j::66]) for j in range(66)] for w in words]
for h in range(66):
    assert sum(w[i]*w[(i+h)%66] for i in range(66) for w in M) == (
        3192 if not h else 52 if h % 6 else -260)
print('Projections of lengths 78 and 66 verified.')
for name, result in [('Linear', O), ('Quadratic', Q)]:
    print(name, 'residuals', [result[h,q] for q in (1,2) for h in range(6)])
