import sys
from dataclasses import dataclass
sys.setrecursionlimit(100000)

@dataclass
class Tromino:
    cells: tuple   # three (row, col) squares
    color: int     # 0, 1 or 2

def tileTromino(n, missingRow, missingCol):
    """Tile a 2^n x 2^n board (missing one square) with L-trominoes,
    3-coloured so edge-adjacent trominoes differ. Divide and Conquer tiling."""
    size = 1 << n
    if n < 1 or not (0 <= missingRow < size and 0 <= missingCol < size):
        raise ValueError("bad input")
    shapes = []  # list of 3-cell tuples

    def solve(top, left, s, mr, mc):
        # board [top, top+s) x [left, left+s), hole at (mr, mc)
        if s == 2:
            shapes.append(tuple((top+i, left+j) for i in (0, 1) for j in (0, 1)
                                if (top+i, left+j) != (mr, mc)))
            return
        h = s // 2
        cr, cc = top + h, left + h
        quads = [(top, left), (top, cc), (cr, left), (cr, cc)]
        holes, center = [], []
        for (qt, ql) in quads:
            if qt <= mr < qt + h and ql <= mc < ql + h:
                holes.append((mr, mc))
            else:  # hole = the central square of this quadrant touching the centre
                r = cr - 1 if qt == top else cr
                c = cc - 1 if ql == left else cc
                holes.append((r, c)); center.append((r, c))
        shapes.append(tuple(center))          # central tromino
        for (qt, ql), (r, c) in zip(quads, holes):
            solve(qt, ql, h, r, c)

    solve(0, 0, size, missingRow, missingCol)
    colors = color(shapes)
    return [Tromino(t, c) for t, c in zip(shapes, colors)]

def color(shapes):
    owner = {}
    for i, t in enumerate(shapes):
        for cell in t:
            owner[cell] = i
    adj = [set() for _ in shapes]
    for (r, c), i in owner.items():
        for d in ((1, 0), (0, 1)):
            j = owner.get((r+d[0], c+d[1]))
            if j is not None and j != i:
                adj[i].add(j); adj[j].add(i)
    col = [-1] * len(shapes)
    # DSATUR-style backtracking (graph is planar and always 3-colourable)
    def pick():
        best, key = -1, None
        for v in range(len(shapes)):
            if col[v] == -1:
                sat = len({col[u] for u in adj[v] if col[u] != -1})
                k = (sat, len(adj[v]))
                if key is None or k > key:
                    best, key = v, k
        return best
    def bt(left):
        if left == 0:
            return True
        v = pick()
        used = {col[u] for u in adj[v]}
        for c in range(3):
            if c not in used:
                col[v] = c
                if bt(left - 1):
                    return True
                col[v] = -1
        return False
    assert bt(len(shapes))
    return col

def verify(n, r, c):
    size = 1 << n
    tiles = tileTromino(n, r, c)
    seen = {}
    for i, t in enumerate(tiles):
        for cell in t.cells:
            assert cell not in seen, "overlap"
            seen[cell] = i
    assert len(seen) == size * size - 1 and (r, c) not in seen, "coverage"
    for (a, b), i in seen.items():
        for d in ((1, 0), (0, 1)):
            j = seen.get((a + d[0], b + d[1]))
            if j is not None and j != i:
                assert tiles[i].color != tiles[j].color, "color clash"
    return len(tiles)

if __name__ == "__main__":
    tests = [(2, 0, 0), (3, 3, 4), (4, 15, 15)]   # 4x4 corner, 8x8 middle, 16x16 corner
    for n, r, c in tests:
        print(f"n={n} missing=({r},{c}): {verify(n, r, c)} trominoes, OK")
