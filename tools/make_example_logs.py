"""Generate SIMULATED example logs for the dashboard.

These files only show what the dashboard can display. They are not
measurements, and they must not be reported as results.

Usage: python tools/make_example_logs.py
Output: data/examples/*.csv
"""
import csv
import random
from collections import deque
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data" / "examples"
HEADER = ["t_ms", "cabin_ppm", "intake_ppm", "state", "blower_pct",
          "window", "fault", "source", "fw"]

SENSOR_TAU_S = 26.0       # First-order lag, about T90 = 60 s (assumption).
WARMUP_S = 20             # Shortened for the example; the real module needs up to 3 min.
WARN_LOW, WARN_MID, WARN_OVERRIDE = 25.0, 50.0, 150.0
SLOPE_PPM_PER_MIN = 2.0
PERSIST_S = 60
STAGE_S, VERIFY_S = 60, 60
WINDOW_MOVE_S = 4


def slope_per_min(samples):
    """Least-squares slope of (t_s, ppm) samples, in ppm per minute."""
    n = len(samples)
    if n < 10:
        return 0.0
    mt = sum(t for t, _ in samples) / n
    mv = sum(v for _, v in samples) / n
    den = sum((t - mt) ** 2 for t, _ in samples)
    return 60 * sum((t - mt) * (v - mv) for t, v in samples) / den if den else 0.0


def simulate(name, duration_s, inside_ppm_min, outside_ppm, stale_from=None, seed=7):
    rng = random.Random(seed)
    cabin = cabin_meas = intake_meas = 1.0
    hist = deque(maxlen=120)
    state, blower, window, stage = "WARMUP", 0, "CLOSED", 0
    since = moved = 0
    hold = high_run = 0
    rows = []

    def enter(new, t):
        nonlocal state, since
        state, since = new, t

    for t in range(duration_s):
        # Cabin air: a source inside, plus exchange with outside air.
        exchange = 0.05 + 0.35 * blower / 100 + (1.6 if window == "OPEN" else 0)
        cabin += (inside_ppm_min(t) + exchange * (outside_ppm(t) - cabin)) / 60
        cabin_meas += (cabin - cabin_meas) / SENSOR_TAU_S
        intake_meas += (outside_ppm(t) - intake_meas) / SENSOR_TAU_S
        c = max(0.0, round(cabin_meas + rng.gauss(0, 0.35), 1))
        i = max(0.0, round(intake_meas + rng.gauss(0, 0.35), 1))
        stale = stale_from is not None and t >= stale_from
        fault = "CABIN_STALE" if stale else "NONE"

        if window in ("OPENING", "CLOSING") and t - moved >= WINDOW_MOVE_S:
            window = "OPEN" if window == "OPENING" else "CLOSED"

        if stale:
            if state != "FAULT":
                enter("FAULT", t)
        elif state == "WARMUP":
            if t >= WARMUP_S:
                enter("NORMAL", t)
        else:
            hist.append((t, c))
            last30 = [v for s, v in hist if t - s < 30]
            mean30 = sum(last30) / len(last30)
            trend = mean30 >= WARN_LOW and slope_per_min(hist) >= SLOPE_PPM_PER_MIN
            hold = hold + 1 if trend or mean30 >= WARN_MID else 0
            high_run = high_run + 1 if c >= WARN_OVERRIDE else 0
            warn = hold >= PERSIST_S or high_run >= 3
            outside = i > c + 5
            age = t - since

            if state == "NORMAL" and warn:
                enter("WARNING", t)
            elif state == "WARNING" and age >= 3:
                stage = 1
                blower = 0 if outside else 100
                enter("MITIGATION", t)
            elif state == "MITIGATION" and age >= STAGE_S:
                enter("VERIFICATION", t)
            elif state == "VERIFICATION" and age >= VERIFY_S:
                if mean30 < WARN_LOW:
                    stage, blower = 0, 0
                    if window == "OPEN":
                        window, moved = "CLOSING", t
                    enter("NORMAL", t)
                elif stage == 1 and not outside:
                    stage = 2
                    window, moved = "OPENING", t
                    enter("MITIGATION", t)
                else:
                    enter("ESCALATION", t)
            elif state == "ESCALATION" and mean30 < WARN_LOW:
                enter("VERIFICATION", t)

        rows.append([t * 1000, "" if stale or state == "WARMUP" else c,
                     "" if state == "WARMUP" else i, state, blower, window,
                     fault, "SIMULATED", "example"])

    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / f"{name}.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(HEADER)
        w.writerows(rows)
    return rows


if __name__ == "__main__":
    clean = lambda t: 1.5
    simulate("inside-source", 780, lambda t: 34 if 90 <= t < 430 else 0, clean)
    simulate("outside-source", 720, lambda t: 0,
             lambda t: 190 if 100 <= t < 420 else 1.5, seed=11)
    simulate("sensor-unplugged", 360, lambda t: 0, clean, stale_from=210, seed=3)
