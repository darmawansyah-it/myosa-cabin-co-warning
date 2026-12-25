# Log format

The ESP32, the sensor emulator, and the replay scripts all write the same CSV format, one line per second and one extra line when the state changes. The serial speed is 115200 baud.

```
t_ms,cabin_ppm,intake_ppm,state,blower_pct,window,fault,source,fw
232000,64.7,1.6,MITIGATION,100,CLOSED,NONE,SIMULATED,v0.3.0
```

| Column | Meaning | Allowed values |
|---|---|---|
| t_ms | Time since the device started | Whole number, never decreasing |
| cabin_ppm | Cabin CO | 0 to 500, or empty when the reading is not valid |
| intake_ppm | CO at the air intake | 0 to 500, or empty when the reading is not valid |
| state | System state | WARMUP, NORMAL, WARNING, MITIGATION, VERIFICATION, ESCALATION, FAULT |
| blower_pct | Blower command | 0 to 100 |
| window | Window position from the limit switches | CLOSED, OPENING, OPEN, CLOSING, UNKNOWN |
| fault | Reason for the fault | NONE, CABIN_STALE, CABIN_CHECKSUM, INTAKE_STALE, INTAKE_CHECKSUM, WINDOW_TIMEOUT, LIMIT_BOTH |
| source | Where the CO data comes from | SIMULATED, BENCH, CAR |
| fw | Firmware version | For example v0.3.0 |

## Rules

1. Leave a CO column empty when the reading is stale, fails its checksum, or is still warming up. Never write 0 for a missing reading.
2. Use one source per file. A run with the emulator is SIMULATED, even when the motor and blower are real.
3. Do not edit a raw log by hand. If a run went wrong, keep the file and explain it in the note.
4. Run `python tools/check_log.py <file>` before you commit.

## Firmware example

```cpp
const char FW_VERSION[] = "v0.3.0";

void printLog(float cabinPpm, bool cabinOk, float intakePpm, bool intakeOk,
              const char* state, int blowerPct, const char* window,
              const char* fault, const char* source) {
  char cabin[8] = "", intake[8] = "";
  if (cabinOk) snprintf(cabin, sizeof(cabin), "%.1f", cabinPpm);
  if (intakeOk) snprintf(intake, sizeof(intake), "%.1f", intakePpm);
  Serial.printf("%lu,%s,%s,%s,%d,%s,%s,%s,%s\n", (unsigned long)millis(),
                cabin, intake, state, blowerPct, window, fault, source, FW_VERSION);
}
```

Other serial messages are allowed. The dashboard skips every line that does not match the format.

## File names

`YYYYMMDD-HHMM-source-short-name.csv`, for example `20270103-1015-bench-window-timeout-run2.csv`.
