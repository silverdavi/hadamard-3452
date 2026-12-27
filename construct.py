"""Build H3452.txt from certificate.json using the Python standard library."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
M = 858
N = 3452


def expand(masks):
    # At y mod 11 use classes 0, nonzero squares, nonsquares.
    # At z mod 13 use 0, H, 2H, 4H, 8H where H = {1,3,9}.
    r = [0, 1, 2, 1, 3, 2, 2, 4, 4, 1, 3, 4, 3]
    s = [0, 1, 2, 1, 1, 1, 2, 2, 2, 1, 2]
    return [[1 - 2 * ((v[t % 6] >> (3*r[t % 13] + s[t % 11])) & 1)
             for t in range(M)] for v in masks]


def frame(words):
    return [[1 - 2 * ((m >> i) & 1) for i in range(24)] for m in words]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def gs(words):
    # Row x of A, AR and A^T R uses indices y-x, -x-y and x+y.
    pattern = ((1, 2, 3, 4), (-2, 1, 4, -3),
               (-3, -4, 1, 2), (-4, 3, -2, 1))
    n = len(words[0])
    for i, blocks in enumerate(pattern):
        for x in range(n):
            row = []
            for j, a in enumerate(blocks):
                w = words[abs(a)-1]
                if i == j:
                    line = w[-x:] + w[:-x]
                elif i == 0 or j == 0:
                    line = [w[(-x-y) % n] for y in range(n)]
                else:
                    line = w[x:] + w[:x]
                row.extend(line if a > 0 else (-u for u in line))
            yield row


def textrow(row):
    assert set(row) <= {-1, 1}
    return ''.join('+' if x == 1 else '-' for x in row) + '\n'


def build():
    data = json.loads((HERE / 'certificate.json').read_text())
    words = expand(data['masks'])
    assert ''.join(map(textrow, words)) == (HERE / 'core.txt').read_text()
    assert [sum(w) for w in words] == [4, 6, 30, 50]
    for h in range(M):
        ac = sum(dot(w, w[h:] + w[:h]) for w in words)
        assert ac == (3432 if h == 0 else -20 if h % 6 == 0 else 4)
    print('All 858 core correlations verified.')
    B = [[sum(w[j::6]) for j in range(6)] for w in words]
    K = list(gs(B))
    D = frame(data['D_columns'])
    E = frame(data['E_rows'])
    for F in (D, E):
        assert len(F) == 20
        for i, v in enumerate(F):
            assert all(sum(v[j:j+6]) == 0 for j in range(0, 24, 6))
            assert all(dot(v, w) == 24 * (i == j) for j, w in enumerate(F))
    corner = []
    for e in E:
        v = [dot(row, e) for row in K]
        vals = [-dot(d, v) for d in D]
        assert all(abs(x) == 24 for x in vals)
        corner.append([x // 24 for x in vals])
    assert all(dot(u, v) == 20*(i == j)
               for i, u in enumerate(corner) for j, v in enumerate(corner))
    print('Frames and order-20 corner verified.')
    pull = [6*(j//M) + j % 6 for j in range(4*M)]
    with (HERE / 'H3452.txt').open('w', encoding='ascii', newline='\n') as out:
        for c, e in zip(corner, E):
            out.write(textrow(c + [e[j] for j in pull]))
        for i, k in enumerate(gs(words)):
            out.write(textrow([d[pull[i]] for d in D] + k))
    print('Wrote H3452.txt.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable Python assertions.')
    build()
