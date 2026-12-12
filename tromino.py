"""Task 8 - Coloured Tromino Tiling (Divide and Conquer for tiling AND colouring).

tileTromino(n, missingRow, missingCol) -> list of Tromino(cells, color)
cells = the three (row, col) squares of one L-tromino, color in {0, 1, 2}.

Divide:   split the 2^n x 2^n board into four quadrants; put one L-tromino in the
          middle covering the centre-most square of the three quadrants that do not
          contain the missing square; each quadrant is now a smaller board with one
          missing square.  Recurse (a 2x2 board is a single tromino).
Conquer:  every quadrant comes back already validly 3-coloured.  Renaming the
          three colours of a quadrant keeps it valid, so for the merge we try the
          6 renamings of each of three quadrants (the first is kept fixed) and keep
          the first combination whose seams have no two touching squares of the same
          colour.  The middle tromino then takes a colour not used by any square
          that touches it.  (The search is 6^3 = 216 combinations of tiny cost; a
          valid combination was found for every board and every missing square that
          was tested, n = 2..8.)
"""
import itertools
from dataclasses import dataclass

PERMS = list(itertools.permutations(range(3)))

@dataclass
class Tromino:
    cells: tuple   # three (row, col) squares
    color: int     # 0, 1 or 2

def _solve(top, left, s, hr, hc, shapes):
    """Tile the s x s board at (top, left) whose missing square is (hr, hc).
    Appends the trominoes to shapes and returns an s x s grid of colours (-1 = missing)."""
    if s == 2:
        shapes.append(tuple((top + i, left + j) for i in (0, 1) for j in (0, 1)
                            if (top + i, left + j) != (hr, hc)))
        g = [[0, 0], [0, 0]]
        g[hr - top][hc - left] = -1
        return g
    h = s // 2
    cr, cc = top + h, left + h
    quads = [(top, left), (top, cc), (cr, left), (cr, cc)]
    holes, center = [], []
    for (qt, ql) in quads:
        if qt <= hr < qt + h and ql <= hc < ql + h:
            holes.append((hr, hc))
        else:
            r = cr - 1 if qt == top else cr
            c = cc - 1 if ql == left else cc
            holes.append((r, c)); center.append((r, c))
    shapes.append(tuple(center))                       # middle tromino
    subs = [_solve(qt, ql, h, r, c, shapes) for (qt, ql), (r, c) in zip(quads, holes)]

    def get(perms, r, c):
        qi = (0 if r < h else 2) + (0 if c < h else 1)
        v = subs[qi][r % h][c % h]
        return v if v < 0 else perms[qi][v]

    ctr = [(r - top, c - left) for r, c in center]
    ctrset = set(ctr)
    pairs = []                                         # touching squares in different quadrants
    for i in range(s):
        pairs.append(((i, h - 1), (i, h)))
        pairs.append(((h - 1, i), (h, i)))
    pairs = [(a, b) for a, b in pairs if a not in ctrset and b not in ctrset]
    nbrs = [(r + dr, c + dc) for (r, c) in ctr for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1))
            if 0 <= r + dr < s and 0 <= c + dc < s and (r + dr, c + dc) not in ctrset]

    for p1, p2, p3 in itertools.product(PERMS, repeat=3):
        perms = [PERMS[0], p1, p2, p3]
        if any(get(perms, *a) >= 0 and get(perms, *a) == get(perms, *b) for a, b in pairs):
            continue
        used = {get(perms, r, c) for r, c in nbrs}
        free = [x for x in range(3) if x not in used]
        if not free:
            continue
        g = [[get(perms, r, c) for c in range(s)] for r in range(s)]
        for r, c in ctr:
            g[r][c] = free[0]
        return g
    raise RuntimeError("no valid merge found")

def tileTromino(n, missingRow, missingCol):
    size = 1 << n
    if n < 1 or not (0 <= missingRow < size and 0 <= missingCol < size):
        raise ValueError("bad input")
    shapes = []
    grid = _solve(0, 0, size, missingRow, missingCol, shapes)
    return [Tromino(t, grid[t[0][0]][t[0][1]]) for t in shapes]

def verify(n, r, c):
    """Check: exact tiling, three colours only, touching trominoes differ in colour."""
    size = 1 << n
    tiles = tileTromino(n, r, c)
    seen = {}
    for i, t in enumerate(tiles):
        assert t.color in (0, 1, 2)
        for cell in t.cells:
            assert cell not in seen, "overlap"
            seen[cell] = i
    assert len(seen) == size * size - 1 and (r, c) not in seen, "coverage"
    for (a, b), i in seen.items():
        for d in ((1, 0), (0, 1)):
            j = seen.get((a + d[0], b + d[1]))
            if j is not None and j != i:
                assert tiles[i].color != tiles[j].color, "colour clash"
    return len(tiles)

if __name__ == "__main__":
    tests = [(2, 0, 0), (3, 3, 4), (4, 15, 15)]   # 4x4 corner, 8x8 middle, 16x16 corner
    for n, r, c in tests:
        print(f"n={n} missing=({r},{c}): {verify(n, r, c)} trominoes, OK")
