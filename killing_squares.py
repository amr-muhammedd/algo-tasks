"""Task 6 - Killing Squares (Dynamic Programming).

breakAllSquares(n) -> removedToothpicks: list of (row, col)

Toothpick coordinates: each toothpick is identified by its midpoint on a
(2n+1) x (2n+1) grid:
  horizontal toothpick on line r between columns c, c+1 -> (2r,   2c+1)
  vertical   toothpick on line c between rows    r, r+1 -> (2r+1, 2c)

Dynamic program (a sweep over the toothpicks):
  Number the toothpicks in a fixed sweep order (top line, the verticals below
  it, next line, ...).  Decide them one by one, "keep" or "remove".
  State after deciding toothpicks 0..p  =  the set of squares that are still
  completely unbroken (all their toothpicks so far were kept) and whose
  boundary is not yet fully decided.
  Value of a state  =  the fewest toothpicks removed so far to reach it.
  Transition for toothpick p (identical states are merged, keeping the cheapest):
    keep   : allowed only if no square whose LAST toothpick is p is still unbroken;
    remove : cost + 1, and every unbroken square containing p becomes broken.
  The answer is the cheapest state after the last toothpick; the removed set is
  recovered by following the stored back-pointers.
Speed-up (does not change the optimum): states whose cost plus a lower bound
exceeds a known achievable size are dropped.  The lower bound is
ceil(unbroken unit squares / 2), since one toothpick touches at most 2 unit
squares; the achievable size is the best known value
  n=1: 1,  even n: n*n/2 + 1,  odd n >= 3: (n*n + 3)/2.
The state space is exponential, so this is practical for roughly n <= 8 (n = 9 needs several GB of memory).
"""

def _build(n):
    order = []
    for r in range(n + 1):
        order += [(2*r, 2*c + 1) for c in range(n)]
        if r < n:
            order += [(2*r + 1, 2*c) for c in range(n + 1)]
    pos = {t: i for i, t in enumerate(order)}
    sqs = []
    for k in range(1, n + 1):
        for r in range(n - k + 1):
            for c in range(n - k + 1):
                es = ([(2*r,     2*(c+i)+1) for i in range(k)] +
                      [(2*(r+k), 2*(c+i)+1) for i in range(k)] +
                      [(2*(r+i)+1, 2*c)     for i in range(k)] +
                      [(2*(r+i)+1, 2*(c+k)) for i in range(k)])
                sqs.append(sorted(pos[e] for e in es))
    return order, sqs

def _upper_bound(n):
    if n == 1: return 1
    return n*n//2 + 1 if n % 2 == 0 else (n*n + 3)//2

def breakAllSquares(n):
    if n < 1:
        raise ValueError("n must be >= 1")
    order, sqs = _build(n)
    m = len(order)
    UB = _upper_bound(n)
    touch = [0] * m; finish = [0] * m; start = [0] * m
    unit_bits = 0
    for i, s in enumerate(sqs):
        for p in s:
            touch[p] |= 1 << i
        start[s[0]] |= 1 << i
        finish[s[-1]] |= 1 << i
        if len(s) == 4:
            unit_bits |= 1 << i

    states = {0: 0}            # state -> cheapest cost
    back = []                  # back[p][state_after] = (state_before, removed?)
    started = 0
    for p in range(m):
        started |= start[p]
        new, par = {}, {}
        for alive, cost in states.items():
            a = alive | start[p]
            if not (a & finish[p]):                           # keep toothpick p
                k = a & ~finish[p]
                if k not in new or cost < new[k]:
                    new[k] = cost; par[k] = (alive, False)
            if cost + 1 <= UB:                                # remove toothpick p
                k = a & ~touch[p] & ~finish[p]
                if k not in new or cost + 1 < new[k]:
                    new[k] = cost + 1; par[k] = (alive, True)
        unstarted_units = bin(unit_bits & ~started).count("1")
        keep, keep_par = {}, {}
        for k, c in new.items():
            u = bin(k & unit_bits).count("1") + unstarted_units
            if c + (u + 1) // 2 <= UB:
                keep[k] = c; keep_par[k] = par[k]
        states = keep
        back.append(keep_par)
    if not states:
        raise RuntimeError("no solution within the known bound")
    state = min(states, key=states.get)
    removed = []
    for p in range(m - 1, -1, -1):
        prev, was_removed = back[p][state]
        if was_removed:
            removed.append(order[p])
        state = prev
    return sorted(removed)

def _squares(n):
    for k in range(1, n + 1):
        for r in range(n - k + 1):
            for c in range(n - k + 1):
                yield ([(2*r,     2*(c+i)+1) for i in range(k)] +
                       [(2*(r+k), 2*(c+i)+1) for i in range(k)] +
                       [(2*(r+i)+1, 2*c)     for i in range(k)] +
                       [(2*(r+i)+1, 2*(c+k)) for i in range(k)])

def check(n, removed):
    """True iff every square of every size has at least one removed toothpick."""
    removed = set(removed)
    return all(any(t in removed for t in sq) for sq in _squares(n))

def drawBoard(n, removed):
    """ASCII picture of the board; removed toothpicks show as gaps."""
    g = [[' '] * (2*n+1) for _ in range(2*n+1)]
    for i in range(2*n+1):
        for j in range(2*n+1):
            if i % 2 == 0 and j % 2 == 0: g[i][j] = '+'
            elif i % 2 == 0:              g[i][j] = '-'
            elif j % 2 == 0:              g[i][j] = '|'
    for (a, b) in removed:
        g[a][b] = ' '
    return "\n".join("".join(row) for row in g)

if __name__ == "__main__":
    for n in (2, 3, 4, 5):
        out = breakAllSquares(n)
        assert check(n, out)
        print(f"n = {n}: {len(out)} toothpicks removed")
        print("removedToothpicks =", out)
        print(drawBoard(n, out))
        print()
