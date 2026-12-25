#!/usr/bin/env python3
"""Stdlib-only verifier for the sunflower families in ../data/families.json.

Checks, directly from the definition, that each family consists of distinct
subsets of [n] containing no k-sunflower (k distinct sets whose pairwise
intersections are all equal). Two independent methods:
  (1) pattern enumeration: every k-sunflower arises from a pattern in
      {core, petal_1..petal_k, absent}^n; check none is fully contained.
  (2) for families with C(size,k) <= 5e6, brute force over k-subsets.
Also runs negative controls (planted sunflower must be detected).
"""
import itertools, json, os, sys

def sunflowers_by_pattern(n, k):
    out = set()
    for pat in itertools.product(range(k + 2), repeat=n):
        sets = [0] * k
        for i, p in enumerate(pat):
            if p == 0:
                for j in range(k):
                    sets[j] |= 1 << i
            elif p <= k:
                sets[p - 1] |= 1 << i
        if len(set(sets)) == k:
            out.add(tuple(sorted(sets)))
    return out

def has_sunflower_bruteforce(fam, k):
    for combo in itertools.combinations(fam, k):
        inter = combo[0] & combo[1]
        if all(combo[i] & combo[j] == inter
               for i in range(k) for j in range(i + 1, k)):
            return combo
    return None

def check_family(n, k, fam):
    assert len(fam) == len(set(fam)), "duplicate sets"
    assert all(0 <= s < (1 << n) for s in fam), "set outside [n]"
    famset = set(fam)
    for sun in sunflowers_by_pattern(n, k):
        assert not all(s in famset for s in sun), f"sunflower found: {sun}"
    from math import comb
    if comb(len(fam), k) <= 5_000_000:
        bad = has_sunflower_bruteforce(fam, k)
        assert bad is None, f"brute-force sunflower: {bad}"
        method = "pattern+bruteforce"
    else:
        method = "pattern"
    return method

def main():
    here = os.path.dirname(os.path.abspath(__file__))
    data = json.load(open(os.path.join(here, "..", "data", "families.json")))
    for f in data["families"]:
        method = check_family(f["n"], f["k"], f["sets"])
        assert f["size"] == len(f["sets"])
        print(f"OK n={f['n']} k={f['k']} size={f['size']} "
              f"m({f['n']},{f['k']}) >= {f['size'] + 1} [{method}]")
    # Negative controls: planted sunflowers must be detected.
    # 5 disjoint singletons + core: sets {1,6},{2,6},{3,6},{4,6},{5,6} in n=6
    planted = [0b100001, 0b100010, 0b100100, 0b101000, 0b110000]
    assert has_sunflower_bruteforce(planted, 5) is not None
    try:
        check_family(6, 5, planted)
        raise SystemExit("FAIL: planted sunflower not detected")
    except AssertionError:
        print("OK negative control: planted 5-sunflower detected")
    # Perturbation control: adding all 5 singletons to a valid family check
    try:
        check_family(5, 5, [1, 2, 4, 8, 16])
        raise SystemExit("FAIL: singleton sunflower not detected")
    except AssertionError:
        print("OK negative control: 5 singletons detected as sunflower")
    print("ALL CHECKS PASSED")

if __name__ == "__main__":
    main()
