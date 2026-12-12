"""Task 3 - Security Switches (Decrease and Conquer).

Switches are numbered 1..n from left to right, so switch n is the rightmost.
Rule: switch n can always be toggled; switch i < n can be toggled only if
switch i+1 is on and switches i+2..n are all off.

turnOffSwitches(n) -> (minMoves, toggles) where toggles lists the switch
numbers in the order they are toggled.

Decrease and conquer: let off(k) be the toggle sequence that turns off the
rightmost k switches (all on at the start, everything to their left untouched).
  off(0) = [],  off(1) = [n]
  off(k) = off(k-2)            # turn off the k-2 rightmost switches
           + [n-k+1]           # the k-th switch from the right may now be toggled off
           + reverse(off(k-2)) # turn those k-2 switches back on (every move is reversible)
           + off(k-1)          # finally turn off the remaining k-1 switches
so  T(k) = T(k-1) + 2*T(k-2) + 1  =  floor(2^(k+1) / 3).
"""

def turnOffSwitches(n):
    if n < 1:
        raise ValueError("n must be >= 1")
    off = {0: [], 1: [n]}
    for k in range(2, n + 1):
        off[k] = off[k - 2] + [n - k + 1] + off[k - 2][::-1] + off[k - 1]
    toggles = off[n]
    return len(toggles), toggles

def simulate(n, toggles):
    """Check the rules move by move; returns True iff all switches end up off."""
    on = [True] * (n + 2)          # index 1..n, on[n+1] unused
    for s in toggles:
        if s != n:
            if not on[s + 1] or any(on[j] for j in range(s + 2, n + 1)):
                return False
        on[s] = not on[s]
    return not any(on[1:n + 1])

if __name__ == "__main__":
    for n in (3, 4, 5):
        moves, seq = turnOffSwitches(n)
        print(f"n = {n}: minMoves = {moves}")
        print("  toggles =", seq)
        print("  valid   =", simulate(n, seq))
        print()
