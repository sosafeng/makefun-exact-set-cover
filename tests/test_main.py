import itertools
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from main import solve_one  # noqa: E402


def brute(U, masks):
    full = (1 << U) - 1
    for r in range(len(masks) + 1):
        for combo in itertools.combinations(masks, r):
            u = 0
            for m in combo:
                u |= m
            if u & full == full:
                return r
    return -1


def test_sample():
    out = subprocess.run(
        [sys.executable, str(ROOT / "main.py")],
        input=(ROOT / "sample_in.txt").read_bytes(),
        capture_output=True, check=True,
    ).stdout.decode()
    assert out == (ROOT / "sample_out.txt").read_text()


def test_edge_cases():
    assert solve_one(1, [1]) == 1
    assert solve_one(3, [0b011, 0b110]) == 2
    assert solve_one(3, [0b011]) == -1
    assert solve_one(4, [0b1111, 0b0001]) == 1
    assert solve_one(5, [0, 0b11111]) == 1


def test_random_against_brute_force():
    rng = random.Random(20261227)
    for _ in range(400):
        U = rng.randint(1, 12)
        M = rng.randint(1, 14)
        masks = []
        for _ in range(M):
            mask = 0
            for e in range(U):
                if rng.random() < 0.35:
                    mask |= 1 << e
            masks.append(mask)
        assert solve_one(U, masks) == brute(U, masks), (U, masks)


def test_larger_planted_cover():
    # Planted optimum <= 5 over U=40; solver must not exceed it and
    # must return a feasible exact value (checked via lower bound 5
    # from disjoint private elements).
    rng = random.Random(7)
    U, groups = 40, 5
    masks = []
    for g in range(groups):
        mask = 0
        for e in range(g * 8, g * 8 + 8):
            mask |= 1 << e
        masks.append(mask)
    for _ in range(59):
        mask = 0
        for e in rng.sample(range(U), 6):
            mask |= 1 << e
        masks.append(mask)
    assert solve_one(U, masks) == 5
