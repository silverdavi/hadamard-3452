"""Exhaustive stand-alone Hadamard test. No data beyond H3452.txt needed."""
from pathlib import Path
import sys

N = 3452


def verify(path):
    lines = Path(path).read_bytes().splitlines()
    if len(lines) != N:
        raise ValueError(f'Expected {N} rows, received {len(lines)}')
    rows = []
    for i, line in enumerate(lines):
        if len(line) != N or not set(line) <= {43, 45}:
            raise ValueError(f'Invalid width or alphabet at row {i}')
        rows.append(int(line.replace(b'+', b'0').replace(b'-', b'1'), 2))
    checks = 0
    for i, a in enumerate(rows):
        for j in range(i):
            d = (a ^ rows[j]).bit_count()
            if d != N // 2:
                raise ValueError(f'Rows {i} and {j} have dot product {N-2*d}')
            checks += 1
    print(f'PASS. All {N} rows have {N} signs each.')
    print(f'All {checks:,} distinct pairs differ in exactly {N//2} positions.')
    print(f'H H^T = {N} I.')


if __name__ == '__main__':
    verify(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).with_name('H3452.txt'))
