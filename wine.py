BARRELS = 1000
POISON_DELAY = 30          # days until death
DEADLINE = 35              # five weeks
SLOTS = 5                  # tasting days 0..4 -> deaths on days 30..34 (< day 35)
BASE = SLOTS + 1           # per tester: survives, or dies on one of SLOTS days

def _chunks(lo, hi, base):
    """Divide [lo,hi) into at most `base` contiguous chunks (digit 0..base-1)."""
    size = -(-(hi - lo) // base)
    return [(lo + k * size, min(hi, lo + (k + 1) * size)) for k in range(base)
            if lo + k * size < hi]

def designWineTests(testers, barrels=BARRELS):
    """Returns (possible, schedule, decoder).
    schedule: list of {tester, day, barrels}; tester t sips from those barrels on that day.
    decoder(deaths): deaths = {tester: day_of_death or None}; returns barrel index."""
    if BASE ** testers < barrels:
        return False, [], None
    plan = {}                                  # (tester, day) -> barrels
    def assign(lo, hi, t):                     # divide and conquer on the barrels
        if hi - lo <= 1:
            return
        for k, (a, b) in enumerate(_chunks(lo, hi, BASE)):
            if k > 0:                          # digit k -> tastes on day k-1
                plan.setdefault((t, k - 1), []).extend(range(a, b))
            assign(a, b, t + 1)
    assign(0, barrels, 0)
    schedule = [{"tester": t, "day": d, "barrels": b} for (t, d), b in sorted(plan.items())]

    def decoder(deaths):
        lo, hi, t = 0, barrels, 0
        while hi - lo > 1:
            day = deaths.get(t)
            k = 0 if day is None else day - POISON_DELAY + 1
            lo, hi = _chunks(lo, hi, BASE)[k]
            t += 1
        return lo
    return True, schedule, decoder

def _simulate(schedule, poisoned):
    first = {}
    for s in schedule:
        if poisoned in s["barrels"]:
            first[s["tester"]] = min(first.get(s["tester"], 99), s["day"])
    return {t: d + POISON_DELAY for t, d in first.items()}

if __name__ == "__main__":
    for n in (10, 8, 4, 3):
        ok, sched, dec = designWineTests(n)
        if not ok:
            print(f"{n} testers: not possible"); continue
        assert all(dec(_simulate(sched, b)) == b for b in range(BARRELS))
        last = max(d for s in sched for d in [s["day"] + POISON_DELAY])
        print(f"{n} testers: possible, all {BARRELS} barrels decoded, last death day {last}")
