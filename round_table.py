"""Task 5 - King Arthur's Round Table.

seatKnights(n, friends) -> seating (list of knight indices around the table).

Every knight is friends with at least half of the others, so by Dirac's theorem
a valid circular seating (a Hamiltonian cycle of the friendship graph) exists.

Small n (<= DP_LIMIT): Held-Karp dynamic programming over subsets.
  reach[S] = bitmask of knights v in S such that some seating of exactly the
  knights S, starting at knight 0, can end at v (every neighbour pair friends).
  reach[S + {k}] gets k whenever some end of S is a friend of k.
  The answer exists if the full set has an end who is a friend of knight 0;
  the seating is then rebuilt backwards through the table.
Large n: polynomial-time path extension + Posa rotation (constructive Dirac proof).
"""
DP_LIMIT = 16

def _check(n, friends, seating):
    return (sorted(seating) == list(range(n)) and
            all(friends[seating[i]][seating[(i + 1) % n]] for i in range(n)))

def _dp(n, adj):
    m = n - 1                                  # knights 1..n-1 are bits 0..m-1
    adj0 = 0
    for j in range(1, n):
        if adj[0] >> j & 1: adj0 |= 1 << (j - 1)
    nb = [adj[j] >> 1 & ((1 << m) - 1) for j in range(1, n)]   # neighbours among 1..n-1
    full = (1 << m) - 1
    reach = [0] * (1 << m)
    for b in range(m):
        if adj0 >> b & 1: reach[1 << b] = 1 << b
    for S in range(1, 1 << m):
        ends = reach[S]
        if not ends: continue
        rest = full & ~S
        while rest:
            low = rest & -rest
            k = low.bit_length() - 1
            rest ^= low
            if ends & nb[k]:
                reach[S | low] |= low
    close = reach[full] & adj0
    if not close:
        return None
    seat = [0]
    v = (close & -close).bit_length() - 1
    S = full
    order = []
    while True:
        order.append(v + 1)
        S2 = S & ~(1 << v)
        if not S2: break
        cand = reach[S2] & nb[v]
        v = (cand & -cand).bit_length() - 1
        S = S2
    return seat + order[::-1]

def _posa(n, adj):
    nbrs = [[j for j in range(n) if adj[i] >> j & 1] for i in range(n)]
    path = [0]
    inpath = {0}
    cycle = False
    while True:
        # extend the path at either end while an outside friend exists
        grew = True
        while grew and len(path) < n:
            grew = False
            for v in nbrs[path[-1]]:
                if v not in inpath:
                    path.append(v); inpath.add(v); grew = True; break
            else:
                for v in nbrs[path[0]]:
                    if v not in inpath:
                        path.insert(0, v); inpath.add(v); grew = True; break
        m = len(path)
        # close the path into a cycle of the same vertices
        a, b = path[0], path[-1]
        if not (adj[a] >> b & 1):
            for i in range(m - 1):
                if adj[a] >> path[i + 1] & 1 and adj[b] >> path[i] & 1:
                    path = path[:i + 1] + path[i + 1:][::-1]
                    break
            else:
                return None
        if m == n:
            return path
        # cycle on m < n knights: find an outside knight with a friend on the cycle
        for i, u in enumerate(path):
            out = next((v for v in nbrs[u] if v not in inpath), None)
            if out is not None:
                path = path[i:] + path[:i]      # cut the cycle just before u
                path = [out] + path             # new path: out, u, ..., (cycle)
                inpath.add(out)
                break
        else:
            return None

def seatKnights(n, friends):
    if n <= 2:
        raise ValueError("n must be > 2")
    adj = [sum(1 << j for j in range(n) if j != i and friends[i][j]) for i in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            if bool(friends[i][j]) != bool(friends[j][i]):
                raise ValueError("friendship must be mutual")
        if 2 * bin(adj[i]).count("1") < n:
            raise ValueError("every knight must be friends with at least half of the knights")
    seating = _dp(n, adj) if n <= DP_LIMIT else _posa(n, adj)
    assert seating is not None and _check(n, friends, seating)
    return seating

def _graph(n, pairs):
    f = [[False] * n for _ in range(n)]
    for a, b in pairs:
        f[a][b] = f[b][a] = True
    return f

if __name__ == "__main__":
    examples = [
        # 1) 4 knights, each friends with exactly half (2 of 4): enemies are 0-2 and 1-3
        ("4 knights, enemies 0-2 and 1-3",
         4, _graph(4, [(0, 1), (1, 2), (2, 3), (3, 0)])),
        # 2) 6 knights: even knights are friends only with odd knights (3 friends each)
        ("6 knights, evens friends with odds only",
         6, _graph(6, [(i, j) for i in range(6) for j in range(i + 1, 6) if (i + j) % 2 == 1])),
        # 3) 8 knights: each is friends with the two knights on each side (4 friends each)
        ("8 knights, friends within distance 2 (numbers wrap around)",
         8, _graph(8, [(i, (i + d) % 8) for i in range(8) for d in (1, 2)])),
    ]
    for title, n, friends in examples:
        seating = seatKnights(n, friends)
        print(title)
        print("  seating =", seating, "(then back to", str(seating[0]) + ")")
        print("  valid   =", _check(n, friends, seating))
        print()
