"""Replay the successful projection, then verify all 4 recovered sign words per hit."""
from pathlib import Path
import subprocess
import tempfile
import json
import project

HERE = Path(__file__).resolve().parent


def reconstruct(text, code):
    L = list(map(int, text.split()))
    assert len(L) == len(code) == 120
    packed = []
    for l, c in zip(L, code):
        assert abs(c) == int(abs(l) == 1)
        b = 0 if abs(l) == 1 else (1 if l > 0 else -1)
        a = l - 10*b
        signs = a, b+c, b-c
        assert all(abs(x) == 1 for x in signs)
        packed.append(sum((x < 0) << j for j, x in enumerate(signs)))
    cells = [sum(packed[i+j] << (3*j) for j in range(5)) for i in range(0, 120, 5)]
    return [cells[i:i+6] for i in range(0, 24, 6)]


def verify(M):
    squares = {x*x % 11 for x in range(1, 11)}
    cls = {0: 0}
    for j in range(4):
        for h in (1, 3, 9):
            cls[(2**j*h) % 13] = 1+j
    def sign(row, t):
        k = 0 if t % 11 == 0 else (1 if t % 11 in squares else 2)
        return (-1)**((row[t % 6] >> (3*cls[t % 13]+k)) & 1)
    W = [[sign(row, t) for t in range(858)] for row in M]
    for h in range(858):
        p = sum(w[t]*w[(t+h) % 858] for w in W for t in range(858))
        assert p == (3432 if h == 0 else 4 if h % 6 else -20)


def main():
    options = [project.text(u) for u in project.generate()]
    assert len(options) == 588
    text = options[422]
    assert text == (HERE.parent / 'projection.txt').read_text()
    print('Recovered the archived projection at zero-based index 422 of 588.')
    with tempfile.TemporaryDirectory() as tmp:
        program = str(Path(tmp) / 'lift')
        subprocess.run(['c++', '-std=c++17', '-O3', str(HERE/'lift.cpp'),
                        '-o', program], check=True)
        out = subprocess.run([program], input=text, text=True, capture_output=True,
                             check=True).stdout.splitlines()
    counts = next(line for line in out if line.startswith('counts '))
    print(counts)
    assert counts == 'counts 57324286 127060 184 4'
    found = []
    for line in out:
        if line.startswith('SOLUTION '):
            M = reconstruct(text, list(map(int, line.split()[1:])))
            verify(M)
            assert M not in found
            found.append(M)
    assert len(found) == 4
    assert json.loads((HERE.parent/'certificate.json').read_text())['masks'] in found
    print('All four labeled solutions checked directly. Certificate recovered.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions.')
    main()
