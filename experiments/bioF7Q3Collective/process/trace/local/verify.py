"""Compare ideal O results against the archived per-seed release scores."""
import argparse
import csv
from math import isclose
from pathlib import Path


ARCHIVE = Path(__file__).resolve().parents[1] / "release" / "out"


def reference(filename, first):
    rows = {}
    with (ARCHIVE / filename).open(newline="") as src:
        for row in csv.DictReader(src):
            seed = int(row["seed"])
            if seed in rows:
                raise ValueError(f"{filename}: duplicate seed {seed}")
            rows[seed] = row
    if set(rows) != set(range(first, first + 128)):
        raise ValueError(f"{filename}: unexpected reference seed set")
    return rows


def fields(prior, d):
    if prior == "S":
        # No separate short write-swap columns in test-seed.csv.
        for col, archived in (("F", "f"), ("XF", "swapF"), ("I", "I6"),
                              ("R", "R640"), ("gain", "gain")):
            yield col, f"0.{d}.{archived}", 2e-7 if col == "gain" else 0.0
        return
    for col, archived in (("F", "joint"), ("XF", "swap"), ("opposite", "opposite")):
        yield col, f"{prior}0.{d}.{archived}", 1e-6
    if d == 32:
        # Original loop I did not require the prior G response.
        for col, archived in (("legacyI", "I.joint"), ("legacyXI", "I.swap"),
                              ("R", "R.joint"), ("XR", "R.swap")):
            yield col, f"{prior}0.{archived}", 1e-6


def verify(path):
    short = reference("test-seed.csv", 69101)
    long = reference("loop-test-seed.csv", 69401)
    expected = {(s, "S", d) for s in short for d in (0, 1, 2, 4, 8)}
    expected.update((s, p, d) for s in long for p in "NAB" for d in (31, 32))
    remaining = expected.copy()
    counts = {"short": 0, "long": 0}
    with path.open(newline="") as src:
        for row in csv.DictReader(src):
            if row["arm"] != "O" or int(row["age"]) != 0:
                continue
            key = seed, prior, d = (int(row["seed"]), row["prior"], int(row["d"]))
            if key not in remaining:
                why = "duplicate" if key in expected else "unexpected"
                raise ValueError(f"{path}: {why} ideal O row {key}")
            remaining.remove(key)
            ref = (short if prior == "S" else long)[seed]
            for col, archived, tol in fields(prior, d):
                a, b = float(row[col]), float(ref[archived])
                if not isclose(a, b, rel_tol=0, abs_tol=tol):
                    raise ValueError(f"{key} {col}={a} vs {archived}={b}, tolerance {tol}")
                counts["short" if prior == "S" else "long"] += 1
    if remaining:
        raise ValueError(f"{path}: missing {len(remaining)} ideal O rows, first {min(remaining)}")
    print(f"Matched {len(expected)} ideal O rows, {sum(counts.values())} scores "
          f"({counts['short']} short, {counts['long']} long).")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    verify(parser.parse_args().csv)
