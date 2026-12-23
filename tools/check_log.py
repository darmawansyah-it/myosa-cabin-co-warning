"""Check log files before they are committed.

Usage: python tools/check_log.py data/bench/*.csv data/car/*.csv
Exit code 1 means at least one file has an error.
"""
import csv
import sys

HEADER = ["t_ms", "cabin_ppm", "intake_ppm", "state", "blower_pct",
          "window", "fault", "source", "fw"]
STATES = {"WARMUP", "NORMAL", "WARNING", "MITIGATION", "VERIFICATION",
          "ESCALATION", "FAULT"}
WINDOWS = {"CLOSED", "OPENING", "OPEN", "CLOSING", "UNKNOWN"}
SOURCES = {"SIMULATED", "BENCH", "CAR"}
GAP_MS = 3000


def check(path):
    errors, gaps, last, sources, n = [], 0, None, set(), 0
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        if next(reader, None) != HEADER:
            return ["header must be " + ",".join(HEADER)], ""
        for line, row in enumerate(reader, start=2):
            if not row:
                continue
            if len(row) != len(HEADER):
                errors.append(f"line {line}: expected {len(HEADER)} columns, found {len(row)}")
                continue
            t, cabin, intake, state, blower, window, fault, source, fw = row
            n += 1
            sources.add(source)
            try:
                t = int(t)
                if last is not None and t < last:
                    errors.append(f"line {line}: time goes backwards")
                elif last is not None and t - last > GAP_MS:
                    gaps += 1
                last = t
                for name, v in (("cabin_ppm", cabin), ("intake_ppm", intake)):
                    if v and not 0 <= float(v) <= 500:
                        errors.append(f"line {line}: {name} is outside 0-500 ppm")
                if not 0 <= float(blower) <= 100:
                    errors.append(f"line {line}: blower_pct is outside 0-100")
            except ValueError:
                errors.append(f"line {line}: a number could not be read")
            for name, v, allowed in (("state", state, STATES), ("window", window, WINDOWS),
                                     ("source", source, SOURCES)):
                if v not in allowed:
                    errors.append(f"line {line}: unknown {name} '{v}'")
            if not fault or not fw:
                errors.append(f"line {line}: fault and fw must not be empty")
            if not cabin and state not in ("WARMUP", "FAULT"):
                errors.append(f"line {line}: no cabin value, but state is {state}")
    if not n:
        errors.append("no data rows")
    if len(sources) > 1:
        errors.append("more than one source in one file: " + ", ".join(sorted(sources)))
    return errors, f"{n} rows, {gaps} gaps over 3 s, source {'/'.join(sorted(sources))}"


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    failed = False
    for path in sys.argv[1:]:
        errors, summary = check(path)
        print(f"{'ERROR' if errors else 'OK   '} {path}: {summary}")
        for e in errors[:10]:
            print("      " + e)
        failed |= bool(errors)
    sys.exit(failed)
