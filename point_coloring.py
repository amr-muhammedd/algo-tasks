"""Task 4 - Point Coloring (Iterative Improvement).

colorPoints(n, points) -> colors, a list of 'B'/'W' (one per point) such that on
every horizontal line (same y) and every vertical line (same x) the numbers of
black and white points differ by at most 1.

Model: every line is a vertex, every point (x, y) is an edge joining the
vertical line x to the horizontal line y.  The graph is bipartite.
Let d(line) = (#black - #white) on that line, and  potential = sum |d(line)|.

Start with any coloring (alternating black/white).  While some line v has
|d(v)| >= 2, say d(v) >= 2 (the other case is symmetric by swapping colours):
  walk a trail of distinct points starting at v: first a black point, then a
  white one, then black, ... always leaving a line by a point of the colour
  opposite to the one used to arrive.  Stop at a line u != v as soon as we
  arrived by a black point and d(u) >= 1, or by a white point and d(u) <= -1.
  Flip every point on the trail.
Lines in the middle of the trail see one black and one white flip (no change);
v changes by -2 and u changes by -2 or +2 in the helpful direction, so the
potential drops by at least 2.  The trail never gets stuck (counting argument)
and cannot return to v by a black point (a closed trail in a bipartite graph has
even length), so each round is an improvement and the loop ends with every
line balanced.
"""

def _balance(points, colors):
    d = {}
    for (x, y), c in zip(points, colors):
        s = 1 if c == 'B' else -1
        d[('x', x)] = d.get(('x', x), 0) + s
        d[('y', y)] = d.get(('y', y), 0) + s
    return d

def check(points, colors):
    """True iff every horizontal/vertical line is balanced (difference <= 1)."""
    return all(abs(v) <= 1 for v in _balance(points, colors).values())

def colorPoints(n, points):
    points = [tuple(p) for p in points]
    if len(points) != n:
        raise ValueError("n must equal the number of points")
    if len(set(points)) != n:
        raise ValueError("points must be distinct")
    # col[i] = +1 black, -1 white
    col = [1 if i % 2 == 0 else -1 for i in range(n)]
    ends = [(('x', x), ('y', y)) for (x, y) in points]
    inc = {}                                   # line -> list of point indices
    for i, (a, b) in enumerate(ends):
        inc.setdefault(a, []).append(i)
        inc.setdefault(b, []).append(i)
    d = {v: sum(col[i] for i in lst) for v, lst in inc.items()}

    def other(i, v):
        a, b = ends[i]
        return b if v == a else a

    while True:
        bad = next((v for v in d if abs(d[v]) >= 2), None)
        if bad is None:
            break
        sgn = 1 if d[bad] > 0 else -1          # colour in excess at the start line
        used, trail = set(), []
        v, want = bad, sgn                     # first point has the excess colour
        while True:
            i = next(j for j in inc[v] if j not in used and col[j] == want)
            used.add(i); trail.append(i)
            v = other(i, v)
            arrived = want
            # stop if the arrival line can absorb the flip
            if v != bad and d[v] * arrived >= 1:
                break
            want = -arrived
        for i in trail:
            a, b = ends[i]
            d[a] -= 2 * col[i]; d[b] -= 2 * col[i]
            col[i] = -col[i]
    return ['B' if c == 1 else 'W' for c in col]

if __name__ == "__main__":
    examples = [
        ("4 points in a square", [(0, 0), (0, 1), (1, 0), (1, 1)]),
        ("5 points, one shared vertical line x = 0", [(0, 0), (0, 1), (0, 2), (0, 3), (1, 0)]),
        ("3x3 grid", [(x, y) for x in range(3) for y in range(3)]),
    ]
    for title, pts in examples:
        res = colorPoints(len(pts), pts)
        print(title)
        for p, c in zip(pts, res):
            print("  ", p, c)
        print("   balanced =", check(pts, res))
        print()
