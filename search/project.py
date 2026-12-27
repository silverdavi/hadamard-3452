"""Enumerate a restricted class of length-78 projections in the successful shape."""
from collections import defaultdict
from itertools import product
from pathlib import Path

Z = [0, 1, 2, 1, 3, 2, 2, 4, 4, 1, 3, 4, 3]
alphabet = (1, -1, 9, -9, 11, -11)
target = (3232, -220, -220, 44, 44, 44)


def total(a):
    return a[0] + 3*sum(a[1:])


def corr(a, b, z):
    return sum(a[Z[k]] * b[Z[(k+z) % 13]] for k in range(13))


def signature(a, b):
    h = tuple(corr(a, a, q) + 5*corr(b, b, q) for q in range(3))
    k = tuple(corr(a, b, q) + corr(b, a, q) + 4*corr(b, b, q)
              for q in range(3))
    return h + k


def block(a_sum, b_sum):
    A = [a for a in product(alphabet, repeat=5) if total(a) == a_sum]
    B = [b for b in product(alphabet, repeat=5) if total(b) == b_sum]
    for a in A:
        for b in B:
            if corr(a, a, 0) + 5*corr(b, b, 0) > 3232 - 3*78:
                continue
            # Simultaneously negate z in the block to choose a representative.
            if (a, b) > (a[:1]+a[3:]+a[1:3], b[:1]+b[3:]+b[1:3]):
                continue
            yield signature(a, b), (a, b)


def pairs(a, b):
    for (p, x), (q, y) in product(a, b):
        yield tuple(u+v for u, v in zip(p, q)), (x, y)


def generate():
    a, b, c, d = [list(block(i, j)) for i, j in [(-1, 1), (1, 1), (5, 5), (5, 9)]]
    print('Block list sizes', *map(len, (a, b, c, d)))
    left = defaultdict(list)
    for s, r in pairs(a, d):
        left[tuple(x-y for x, y in zip(target, s))].append(r)
    for s, (y, z) in pairs(b, c):
        for x, w in left.get(s, ()):
            yield (x, y, z, w)


def text(proj):
    return ''.join(' '.join(map(str, v)) + '\n'
                   for a, b in proj for v in [a] + [b]*5)


if __name__ == '__main__':
    reference = (Path(__file__).resolve().parent.parent/'projection.txt').read_text()
    hits = [text(p) for p in generate()]
    print('Number of labeled representatives', len(hits))
    print('Reference match', [i for i, v in enumerate(hits) if v == reference])
