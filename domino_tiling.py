"""Task 2 - Domino Tiling (Brute Force).

tileDominoes(n, missing1, missing2) -> (possible, dominoes)
Each domino is returned as a pair of cells ((r1, c1), (r2, c2)).

Brute force: scan the board in row-major order, take the first uncovered square
and try to cover it with a domino going right, then going down; if neither
choice leads to a full tiling, undo and backtrack.  Before searching we reject
inputs that cannot work by counting (odd number of squares, or unequal numbers
of black and white squares); without this the search would have to explore a
huge tree just to prove "impossible".
"""

def tileDominoes(n, missing1, missing2):
    if not 2 <= n <= 8:
        raise ValueError("n must be between 2 and 8")
    m1, m2 = tuple(missing1), tuple(missing2)
    for r, c in (m1, m2):
        if not (0 <= r < n and 0 <= c < n):
            raise ValueError("missing square outside the board")
    if m1 == m2:
        raise ValueError("the two missing squares must be different")

    covered = [[False] * n for _ in range(n)]
    covered[m1[0]][m1[1]] = covered[m2[0]][m2[1]] = True

    free = [(r, c) for r in range(n) for c in range(n) if not covered[r][c]]
    black = sum(1 for r, c in free if (r + c) % 2 == 0)
    if len(free) % 2 == 1 or black != len(free) - black:
        return False, []

    dominoes = []

    def solve(pos):
        while pos < n * n and covered[pos // n][pos % n]:
            pos += 1
        if pos == n * n:
            return True
        r, c = divmod(pos, n)
        covered[r][c] = True
        for r2, c2 in ((r, c + 1), (r + 1, c)):          # right, then down
            if r2 < n and c2 < n and not covered[r2][c2]:
                covered[r2][c2] = True
                dominoes.append(((r, c), (r2, c2)))
                if solve(pos + 1):
                    return True
                dominoes.pop()
                covered[r2][c2] = False
        covered[r][c] = False
        return False

    if solve(0):
        return True, list(dominoes)
    return False, []

def check(n, missing1, missing2, dominoes):
    """True iff the dominoes cover every non-missing square exactly once."""
    seen = {tuple(missing1), tuple(missing2)}
    for (a, b) in dominoes:
        if abs(a[0] - b[0]) + abs(a[1] - b[1]) != 1:
            return False
        for cell in (a, b):
            if cell in seen or not (0 <= cell[0] < n and 0 <= cell[1] < n):
                return False
            seen.add(cell)
    return len(seen) == n * n

def show(n, missing, dominoes):
    """ASCII picture: X = missing, same letter = same domino."""
    g = [["?"] * n for _ in range(n)]
    for r, c in missing:
        g[r][c] = "X"
    letters = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
    for i, (a, b) in enumerate(dominoes):
        g[a[0]][a[1]] = g[b[0]][b[1]] = letters[i % len(letters)]
    return "\n".join(" ".join(row) for row in g)

if __name__ == "__main__":
    examples = [
        ("4x4, missing (0,0) and (0,1)", 4, (0, 0), (0, 1)),
        ("5x5, odd board", 5, (0, 0), (0, 1)),
        ("8x8, missing (0,0) and (7,6)", 8, (0, 0), (7, 6)),
    ]
    for title, n, a, b in examples:
        ok, d = tileDominoes(n, a, b)
        print(title)
        print("  possible =", ok)
        if ok:
            print("  dominoes =", d)
            print("  valid    =", check(n, a, b, d))
            print(show(n, [a, b], d))
        print()
