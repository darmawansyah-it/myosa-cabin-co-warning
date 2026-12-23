# Cabin CO warning with verified ventilation

[FILL: one sentence on what the system does and for whom]

![Prototype](blog/[FILL: photo-file.jpg])

**Dashboard:** https://darmawansyah-it.github.io/myosa-cabin-co-warning/
**Blog:** [blog/blog.md](blog/blog.md)
**DOI:** [FILL: Zenodo DOI after the first release]

> Research demonstrator, not a certified safety device. The warning logic runs on the ESP32 and does not need the internet.

## Claims and evidence

Each claim points to the raw file that supports it.

| Claim | Result | Source | Runs | Evidence | Firmware |
|---|---|---|---|---|---|
| A stale cabin sensor leads to FAULT | [FILL: seconds, min to max] | [FILL] | 3 | [FILL: link to CSV files] | [FILL] |
| A blocked window leads to FAULT | [FILL] | [FILL] | 3 | [FILL] | [FILL] |
| Valid frame to actuator command | [FILL: ms] | [FILL] | [FILL] | [FILL] | [FILL] |
| Trend rule compared with fixed 70 ppm for over 30 s | [FILL] | SIMULATED | [FILL] | [FILL: notebook] | not applicable |

## What did not work

[FILL: false alarms, failed runs, sensor limits, and what you changed]

## Data labels

| Label | Meaning |
|---|---|
| SIMULATED | Generated CO data, or the ZE07-CO emulator |
| BENCH | Real sensors on the test bench |
| CAR | Real sensors during a normal journey, indicative only |

## Hardware

| Part | Use | I2C address or pin |
|---|---|---|
| MYOSA motherboard (ESP32-WROOM-32E) | Main controller | |
| MYOSA OLED display, 0.96 inch | CO value and system state | 0x3C |
| MYOSA BMP180 module | Temperature context | 0x77 |
| MYOSA MPU6050 module | [FILL: used or not used in this version] | 0x69 |
| MYOSA APDS9960 module | [FILL: used or not used in this version] | 0x39 |
| MYOSA buzzer | Warning sound | GPIO12 |
| ZE07-CO, two units | Cabin and intake CO | [FILL: UART pins] |
| Second ESP32 board | ZE07-CO emulator for SIMULATED runs | [FILL: UART pins] |
| [FILL: motor driver, INA219, limit switches, blower] | [FILL] | [FILL] |

The MYOSA kit was provided for IEEE MYOSA 7.0. [FILL: wiring photo. Check every address with an I2C scanner before you publish this table.]

## Run it yourself

1. [FILL: board, Arduino core version, and library versions]
2. [FILL: steps to upload the firmware]
3. Open the dashboard in Chrome or Edge on a laptop and press Connect USB.

## Repository

| Folder | Contents |
|---|---|
| firmware/ | ESP32 code |
| hardware/ | Wiring, drawings, photos |
| data/ | Raw logs and manifest.json |
| analysis/ | Notebooks, committed with their outputs |
| blog/ | Competition blog |
| tools/ | Log checker and example generator |

## Acknowledgements

We thank our faculty mentor, Dr. Ngurah Indra ER, and our graduate student mentor, I Gede Wahyu Wiranata (Master's Program in Electrical Engineering, Universitas Udayana).

The dashboard starter was provided by Dr. Ngurah Indra ER. The team adapted it and produced the firmware, hardware, tests, and data. [FILL: check that this describes your work correctly]

## License

MIT. See [LICENSE](LICENSE).
