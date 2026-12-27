#!/usr/bin/env python3
"""Exact minimum set cover solver.

Input (stdin):
    T
    For each case: U M, then M lines "k e1 e2 ... ek"
Output: one integer per line, the exact minimum number of subsets
covering {0..U-1}, or -1 if impossible.

Method: branch-and-bound over uncovered-element bitmasks.
  * dominated subsets removed up front,
  * multi-start greedy upper bound (plain, frequency-weighted and
    forced-first-set variants, each pruned of redundant sets),
  * lower bounds: ceil(remaining / max new coverage) and a greedy
    packing bound (elements no single subset covers two of),
  * branch on the uncovered element with fewest covering subsets
    (forced move when that count is 1), dominated branches pruned,
  * memoisation on the uncovered mask.
Standard library only, no network.
"""
import sys

sys.setrecursionlimit(10000)


def solve_one(U, masks_in):
    full = (1 << U) - 1
    # Deduplicate, drop empty, check feasibility.
    masks = list({m & full for m in masks_in if m & full})
    union = 0
    for m in masks:
        union |= m
    if union != full:
        return -1
    if full == 0:
        return 0

    # Remove dominated subsets: if A <= B, A is never needed.
    masks.sort(key=lambda m: -m.bit_count())
    kept = []
    for m in masks:
        dominated = False
        for k in kept:
            if m | k == k:  # m subset of k
                dominated = True
                break
        if not dominated:
            kept.append(m)
    masks = kept
    if len(masks) == 1:
        return 1

    # Multi-start greedy upper bound. A single greedy path often
    # overshoots the optimum by one, which weakens every prune in
    # the search below; a handful of deterministic variants (plain
    # max-coverage, frequency-weighted coverage favouring rare
    # elements, and forcing each of the three largest subsets
    # first; eight variants in total, more cost more than they
    # save) usually closes that gap. Each cover is then pruned of
    # redundant sets. Cost is negligible at M <= 64.
    freq = [0] * U
    for m in masks:
        mm = m
        while mm:
            lsb = mm & -mm
            freq[lsb.bit_length() - 1] += 1
            mm ^= lsb
    rarity = [1.0 / f if f else 0.0 for f in freq]

    def greedy_cover(weighted, flip_ties, first):
        uncovered = full
        chosen = []
        if first:
            chosen.append(first)
            uncovered &= ~first
        while uncovered:
            best_m, best_key = 0, None
            for m in masks:
                new = m & uncovered
                if not new:
                    continue
                if weighted:
                    score = 0.0
                    mm = new
                    while mm:
                        lsb = mm & -mm
                        score += rarity[lsb.bit_length() - 1]
                        mm ^= lsb
                else:
                    score = float(new.bit_count())
                key = (score, m if flip_ties else -m)
                if best_key is None or key > best_key:
                    best_key, best_m = key, m
            chosen.append(best_m)
            uncovered &= ~best_m
        # Drop redundant sets (latest first): a set whose elements
        # are all covered by the others only inflates the bound.
        i = len(chosen) - 1
        while i >= 0:
            rest_union = 0
            for j, m in enumerate(chosen):
                if j != i:
                    rest_union |= m
            if rest_union == full:
                chosen.pop(i)
            i -= 1
        return len(chosen)

    greedy = min(
        greedy_cover(w, False, first)
        for w in (False, True)
        for first in [0] + masks[:3]
    )
    best = [greedy]

    # Per-element covering subsets and union of subsets covering it
    # (for the packing bound).
    elem_subsets = [[] for _ in range(U)]
    elem_union = [0] * U
    for m in masks:
        mm = m
        while mm:
            lsb = mm & -mm
            e = lsb.bit_length() - 1
            elem_subsets[e].append(m)
            elem_union[e] |= m
            mm ^= lsb

    max_mask_pop = masks[0].bit_count()
    memo = {}

    def lower_bound(uncovered, need):
        # Packing bound. Once it reaches `need` the caller prunes
        # regardless of the ceil bound, so skip that scan.
        rest = uncovered
        packing = 0
        while rest:
            lsb = rest & -rest
            e = lsb.bit_length() - 1
            packing += 1
            if packing >= need:
                return packing
            rest &= ~elem_union[e]
        # Ceil bound with actual max new coverage.
        remaining = uncovered.bit_count()
        cap = max_mask_pop if max_mask_pop < remaining else remaining
        max_new = 1
        for m in masks:
            c = (m & uncovered).bit_count()
            if c > max_new:
                max_new = c
                if max_new >= cap:
                    break
        ceil_b = -(-remaining // max_new)
        return packing if packing > ceil_b else ceil_b

    def search(uncovered, depth):
        if not uncovered:
            if depth < best[0]:
                best[0] = depth
            return
        if depth + 1 >= best[0]:
            # Even one more subset cannot improve unless it finishes;
            # handled below via lower bound >= 1, so prune unless
            # a single subset covers everything remaining.
            if depth + 1 == best[0]:
                for m in masks:
                    if m & uncovered == uncovered:
                        best[0] = depth + 1
                        break
            return
        seen = memo.get(uncovered)
        if seen is not None and seen <= depth:
            return
        memo[uncovered] = depth
        if depth + lower_bound(uncovered, best[0] - depth) >= best[0]:
            return

        # Branch element: fewest covering subsets (MRV).
        branch_subsets = None
        rest = uncovered
        while rest:
            lsb = rest & -rest
            e = lsb.bit_length() - 1
            subs = elem_subsets[e]
            if branch_subsets is None or len(subs) < len(branch_subsets):
                branch_subsets = subs
                if len(subs) <= 1:
                    break
            rest ^= lsb

        # Candidate branches, best new coverage first; drop branches
        # whose new coverage is dominated by another branch's.
        cands = []
        for m in branch_subsets:
            cands.append((-(m & uncovered).bit_count(), m))
        cands.sort()
        covers = [m & uncovered for _, m in cands]
        for i, (_, m) in enumerate(cands):
            ci = covers[i]
            dominated = False
            for j, cj in enumerate(covers):
                if j != i and ci | cj == cj and (cj != ci or j < i):
                    dominated = True
                    break
            if dominated:
                continue
            search(uncovered & ~m, depth + 1)

    search(full, 0)
    return best[0]


def solve() -> None:
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return
    it = iter(data)
    t = next(it)
    out = []
    for _ in range(t):
        try:
            U = next(it)
            M = next(it)
        except StopIteration:
            break
        masks = []
        for _ in range(M):
            try:
                k = next(it)
            except StopIteration:
                k = 0
            mask = 0
            for _ in range(k):
                try:
                    e = next(it)
                except StopIteration:
                    break
                if 0 <= e < U:
                    mask |= 1 << e
            masks.append(mask)
        out.append(str(solve_one(U, masks)))
    sys.stdout.write("\n".join(out) + ("\n" if out else ""))


if __name__ == "__main__":
    solve()
