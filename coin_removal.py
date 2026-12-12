"""Task 1 - Coin Removal (Greedy).

removeCoins(n, coins) -> (possible, flips)
coins is a list/string of 'H' (heads) and 'T' (tails).  flips lists the
positions (0-based, in the original row) of the coins in the order they are
removed.

Which rows can be cleared?  Exactly those with an ODD number of heads.
  * Necessity: let H = number of heads and P = number of adjacent pairs of coins
    that are both still present.  Removing a heads coin with k present neighbours
    lowers P by k and changes H by -1 plus k flips of +-1, i.e. by an amount of
    parity 1+k.  So H+P changes parity on every move.  A full clearing takes n
    moves and ends at H = P = 0, while at the start P = n-1.  Hence
    H + (n-1) and 0 differ in parity n times (n moves), which forces H to be odd.
    (Also confirmed by exhaustive search for every row with n <= 10.)
  * Sufficiency (the greedy rule below): always remove the LEFTMOST heads coin.
    In a piece with an odd number of heads, everything left of that coin is tails.
    After removing it, the left part has exactly one head (its right end) and the
    right part has (heads - 1) +/- 1 = odd heads, so every non-empty piece again
    has an odd number of heads and a leftmost heads coin exists.  Repeat.
"""

def removeCoins(n, coins):
    coins = [c.upper() for c in coins]
    if len(coins) != n or any(c not in "HT" for c in coins):
        raise ValueError("coins must be n characters, each 'H' or 'T'")
    if coins.count("H") % 2 == 0:
        return False, []
    state = [c == "H" for c in coins]            # True = heads
    present = [True] * n
    flips = []
    for _ in range(n):
        i = next(j for j in range(n) if present[j] and state[j])   # leftmost heads
        present[i] = False
        flips.append(i)
        for j in (i - 1, i + 1):                                    # original neighbours
            if 0 <= j < n and present[j]:
                state[j] = not state[j]
    return True, flips

def check(n, coins, flips):
    """Replay the moves and confirm every move is legal and every coin is removed."""
    state = [c.upper() == "H" for c in coins]
    present = [True] * n
    for i in flips:
        if not (0 <= i < n and present[i] and state[i]):
            return False
        present[i] = False
        for j in (i - 1, i + 1):
            if 0 <= j < n and present[j]:
                state[j] = not state[j]
    return not any(present)

if __name__ == "__main__":
    for coins in ("HTHH", "TTHTT", "THHHT", "HHTT"):
        n = len(coins)
        ok, flips = removeCoins(n, coins)
        print("coins =", coins)
        print("  possible =", ok, "  flips =", flips)
        if ok:
            print("  valid    =", check(n, coins, flips))
        print()
