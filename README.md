# Cyberattack-Based Anti-Drone Simulator

**AASTMT - CCY4301 Cyber Physical Systems Security | Fall 2026**

**Version 1.1:** latest message-level DoS simulation and live GUI counters. See [CHANGELOG.md](CHANGELOG.md).

A **software-only** Python simulation of a modeled unauthorized UAV approaching a restricted facility. It tests three *synthetic cyberattack effects* (GPS spoofing, temporary communication denial, and false telemetry), records navigation/communication data, applies a rule-based selection and safety gate, and compares mission outcomes to a no-action baseline.

> **Safety:** No physical UAV, radio transmission, GNSS signal, actual jamming, live network exploitation, or drone takeover capability is used. The effects are deliberately abstract. Results are not claims about real-world drone performance.

## Preview / capability

- Animated Pygame CE 2D flight view, restricted facility, routes and a live communication-message dashboard
- Keyboard and clickable controls for baseline and three scenarios
- Separate Drone, Monitoring, Decision, Attack, and Evaluation modules
- Per-step synthetic controller messages with recorded delivery, drops, delays, stale expirations and consecutive misses
- Deterministic experiment suite and reproducible CSV/PNG exports
- Rule-based safety/authorization gates; no machine learning required
- Unit tests runnable without Pygame or a display

## Project structure

```text
CPS-Anti-Drone-Simulator/
├── CHANGELOG.md               # What changed in version 1.1
├── main.py                    # Interactive GUI (launch this)
├── drone.py                   # 1. UAV movement and fallback behavior
├── monitoring.py              # 2. Tracking, anomaly alerts, threat rule
├── decision.py                # 3. Selection, authorization, safety and event logging
├── attacks.py                 # 4. Synthetic message/data changes
├── evaluation.py              # 5. Mission and safety measurements
├── simulation.py              # Wires together five modules and controls trial time
├── run_experiments.py         # Batch-run and export reproducible results
├── requirements.txt
├── tests/test_simulation.py
├── data/summary.csv           # Generated synthetic experiment results
├── data/monitoring.csv        # Step-by-step synthetic measurements
├── data/paths.csv             # Trajectory coordinates
├── results/flight_paths.png   # Generated trajectory figure
├── results/path_deviation.png # Generated deviation figure
├── results/communication_messages.png # DoS message-level timeline
├── docs/
│   ├── technical_report.md
│   ├── technical_report.pdf
│   ├── technical_report.html
│   ├── report.css
│   ├── architecture-and-flowcharts.md
│   ├── limitations.md
│   ├── demo_and_presentation.md
│   └── team_contributions_template.md
└── .github/workflows/tests.yml
```

## Installation (Windows)

Requirements: Python 3.12+ (headless suite verified on Python 3.13; designed for Python 3.14 with pygame-ce) and internet access for installing packages.

Open the project folder in VS Code, open Terminal, and run:

```powershell
py -m pip install -r requirements.txt
```

If `py` is unavailable, use `python` instead. The package **pygame-ce** is installed but imported using `import pygame`.

## Run the GUI

```powershell
py main.py
```

| Control | Action |
|---|---|
| `0` / Baseline button | Normal flight without an attack |
| `1` / GPS Spoofing button | Inject synthetic position offset |
| `2` / Communication DoS button | Drop/delay synthetic command messages; drone holds after five misses |
| `3` / False Telemetry button | Inject inaccurate speed reading |
| `Space` | Pause / resume |
| `R` | Restart selected experiment |
| `Esc` | Close window |

Each experiment is reset to the same starting state; simulated effects begin at step 60. Experiments end at step 320. At 30 frames per second, that is about 10.7 seconds of simulated on-screen runtime per trial. No physical time-to-distance conversion is made.

## Export report data and plots

```powershell
py run_experiments.py
```

The script runs the baseline and three attack scenarios, recreating `data/summary.csv`, `data/monitoring.csv`, `data/paths.csv`, `results/flight_paths.png`, `results/path_deviation.png`, and `results/communication_messages.png`. **All data are generated, synthetic observations.**

To run headless unit tests:

```powershell
py -m unittest discover -s tests -v
```

## Architecture and purpose

| Module | Purpose |
|---|---|
| `drone.py` | Simulated position, altitude, navigation, speed, status and trajectories |
| `monitoring.py` | Actual-vs-reported state checks, link status, alerts, record of step data |
| `decision.py` | Rule-based threat check input, approved-scenario selection, authorization/safety gate and outcome log |
| `attacks.py` | Synthetic GPS offset, per-step controller message delivery/drop/delay/expiry, and speed telemetry corruption |
| `evaluation.py` | Position error, deviation, communication loss, alert onset, mission completion/disruption and safety |

`simulation.py` coordinates the timing. `main.py` is the graphical front end. For diagrams, see [Architecture and attack flowcharts](docs/architecture-and-flowcharts.md).

## Modeling assumptions

- Scenario: an **unauthorized** UAV intends to reach `(800, 200)` in a synthetic 2D space. The protected facility occupies `x=760..880, y=145..295`.
- Initial position `(50, 200)`, nominal speed `3` simulator units/step, constant altitude `50` abstract units.
- Baseline completes its mission in the model; each intervention begins at step `60`, starts from equivalent state and is run independently.
- GPS spoofing adds `(60, 40)` to reported position; the modeled guidance uses those reports.
- DoS starts at step 60 for `85` steps. One *synthetic* `CONTINUE_MISSION` message is generated each step. During that window, 4 of every 5 are dropped and the remaining message is delayed 90 steps (longer than the 5-step freshness window). Five consecutive misses trigger a holding response; fresh delivery resumes at step 145. **No actual network packets or radio signals are generated.**
- False telemetry raises *reported* speed by `10` units, and the modeled controller slows down. This is an intentional **simulation rule**, not a general property of real drones.
- Hard operational boundary: `0 ≤ x ≤ 900`, `0 ≤ y ≤ 500`, `10 ≤ altitude ≤ 120`. Restricted-area entry is a **mission/security outcome** distinct from a safety-limit violation.

## Snapshot of deterministic results

The included CSV reports **one trial per scenario**, not a statistically representative study. Re-run the script to verify; values are simulator units.

| Scenario | Mission result | Max deviation vs baseline | Link outage | Entered restricted zone? |
|---|---|---:|---:|---|
| No action | Completed | N/A | 0 steps | Yes |
| GPS spoofing | Diverted | 70.57 | 0 steps | No |
| Communication DoS | Timed Out | 243.00 | 85 steps | **Yes** |
| False telemetry | Timed Out | 431.54 | 0 steps | No |

**DoS outcome caveat:** The packet-based DoS run does not reach its target within the deadline, but it **does enter the restricted facility zone**. Thus, "mission disrupted" does not mean all restricted-area entry was prevented. The synthetic DoS test records 320 messages sent, 235 delivered, 68 dropped, 17 delayed and 17 stale-expired. The delayed messages are included in the expiration count, so categories must not be summed indiscriminately.

These values measure *the implemented rules* only. Do not interpret a 3/3 disruption in this controlled run as an empirical real-world success probability. See [technical report](docs/technical_report.md) for methodology and caveats.

## Limitations and academic use

The simulator has a deliberately simplified flight controller, synthetic controller messages, and synthetic sensors. It has **no radio hardware, GNSS transmitter, drone network connection, or intrusion code**. Position references are simulator ground truth, which may be unavailable in real deployments. This repository is a student **model and demonstration**, not a certified defense system. Refer to [limitations](docs/limitations.md).

## Source and attribution

Prepared as a course project based on the supplied **CCY4301 Cyber Physical Systems Security** project brief, *Cyberattack-Based Anti-Drone System: Simulation of Cyberattacks Against Unauthorized UAVs and Assessment of Mission Disruption*, AASTMT, Fall 2026. Student/team names and university IDs are intentionally not fabricated; add them to the report before academic submission.

## Publishing with GitHub Desktop

This package can be opened as a Git repository with GitHub Desktop. If you extracted a ZIP that includes `.git`, choose **File → Add local repository** and select the extracted folder, then **Publish repository**. Choose your intended visibility (public/private) before publishing. If `.git` was not preserved by your extraction tool, use **File → New repository**, set the local path to the folder's parent, and move/import the project files before publishing.
