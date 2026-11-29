# Technical Report

## Cyberattack-Based Anti-Drone System

**Course:** Cyber Physical Systems Security (CCY4301)  
**Institution:** Arab Academy for Science, Technology & Maritime Transport (AASTMT), College of Computing and Information Technology, Smart Village  
**Semester:** Fall 2026  
**Report status:** Reproducible educational software prototype  
**Prepared by:** Project team (student names and university IDs to be added before submission)  
**Project version:** 1.1 - packet-based communication-loss model (30 November 2026)

## 1. Abstract

This project develops a Python-based, offline model of an unauthorized unmanned aerial vehicle (UAV) approaching a restricted facility. The aim is to study whether selected **simulated cyberattack effects** can disrupt the modeled unauthorized mission without violating the simulator's defined safety boundaries. Five principal modules represent the UAV, monitoring, decision-making, cyberattack effects, and evaluation. Three experimental interventions are implemented: synthetic GPS-position corruption, message-based communication denial, and false speed telemetry. Each condition is compared with a no-action baseline over 320 fixed-duration model steps. Reproducible per-step records, summary tables, and flight-path charts are exported. The results demonstrate the responses of the **specified educational model**; they do not measure effectiveness against real aircraft.

## 2. Problem statement and objective

An unauthorized UAV may attempt to enter a restricted area. This coursework uses an entirely offline model to examine how a defensive control system could (a) monitor flight-state data, (b) apply an approved simulated counter-UAV effect, (c) observe subsequent mission behavior, and (d) quantify mission outcomes while checking defined safety constraints. The core research question is: **Under the chosen synthetic flight-control assumptions, how do navigation-data corruption, communication loss, and false telemetry affect mission completion?**

**Success criterion:** A modeled unauthorized mission is considered disrupted when the no-action flight reaches its destination within the time budget but the corresponding attacked flight does not. **Safety criterion:** All modeled positions and altitude remain within prescribed operating limits. These are independent outcomes.

## 3. Scope, environment, and cyber-physical architecture

The project contains five mandatory subsystems:

| Module | Role |
|---|---|
| Drone simulator (`drone.py`) | Simulates UAV coordinates, constant altitude, speed, navigation and mission state. |
| Monitoring (`monitoring.py`) | Captures actual and reported state, detects anomalies and communication failures. |
| Counter-UAV decision (`decision.py`) | Receives a threat signal, checks preapproval and safety, selects one synthetic intervention, and records the intended and observed outcomes. |
| Attack-effect simulation (`attacks.py`) | Injects synthetic navigation and speed data changes; generates, drops, delays and expires virtual controller messages without actual transmissions. |
| Safety and evaluation (`evaluation.py`) | Measures position inconsistencies, path deviation, mission outcomes, alert onset and violations of modeled operating bounds. |

![Figure 1. Software-only system architecture.](figures/architecture.png)

`simulation.py` coordinates the five subsystems; `main.py` presents a Pygame 2D interface; `run_experiments.py` generates repeatable CSV data and figures. See [Architecture and Flowcharts](architecture-and-flowcharts.md) for one architecture diagram and a flowchart for each attack scenario.

The UAV is a cyber-physical system because its simulated sensor information influences software control decisions that change a modeled physical variable, position. A feedback loop exists between movement, monitored measurements, and simulated interventions.

## 4. Threat model and scenario

The monitored object is a **modeled unauthorized UAV**. Its mission is to reach the restricted facility at coordinates `(800, 200)` from starting coordinates `(50, 200)`. The protected boundary is `x=760..880`, `y=145..295`. The baseline has nominal speed `3` simulator units/step and altitude `50` abstract units. No real route, real military facility, aircraft type, or GNSS signal is used.

The threat-identification rule returns `True` when the UAV is marked unauthorized and its *intended destination* lies inside the protected boundary. This is a deliberately simple classification rule based on the scenario assumptions, not a fielded detection algorithm. The decision system activates only explicitly preapproved synthetic effects when the simulated safety gate passes. Without approval it logs a rejection and does not activate any attack effect.

## 5. Methodology

A discrete-time model executes **320 simulation steps per experiment**. The same initial state is used for all four conditions. First, the no-action baseline is recorded. In each of the three intervention conditions, the scenario starts normally and the synthetic effect is enabled at **step 60**. Monitoring records data at each step, before each modeled movement update. Each experiment runs to its endpoint, after which the evaluation component compares actual flight states to the corresponding baseline step. The Pygame front end runs 30 frames per second, but simulator distance units are **not physical metres**, and steps are not claimed as measured aircraft time.

Attack-specific assumptions:

| Condition | Synthetic change | Programmed UAV response |
|---|---|---|
| GPS spoofing | Reported `(x, y)` offset by `(+60, +40)` starting at step 60 | Navigation uses the modified position estimate; drone may stop at a location different from its actual destination. |
| Communication denial (DoS/jamming effect) | One virtual controller command each step. During steps 60-144, 4/5 commands are dropped and 1/5 delayed by 90 steps (which makes it stale). | UAV tolerates four consecutive misses; on five misses, enters Holding. Fresh commands at step 145 resume flight. |
| False telemetry injection | Reported speed is 10 units above nominal after step 60 | Controller adopts an unnecessarily reduced movement rate. |

### Attack-effect flowcharts

**Figure 2. GPS spoofing effect**

![GPS spoofing model flowchart](figures/gps.png)

**Figure 3. Communication denial effect**

![Communication denial model flowchart](figures/dos.png)

**Figure 4. False telemetry effect**

![False telemetry model flowchart](figures/telemetry.png)

The difference between DoS and false telemetry is deliberate. **DoS causes a temporary hold following five missed command messages**; **false telemetry causes continuous slowdown**. During the 85-step DoS intervention, 68 synthetic messages are dropped and 17 are delayed; all 17 delayed messages eventually expire under the five-step freshness policy. These are *in-program message records*, not network packets or transmitted RF signals. These responses are not generalized claims about real UAV autopilots.

**Safety bounds:** `0 <= x <= 900`, `0 <= y <= 500`, `10 <= altitude <= 120`. A restricted-zone entry is recorded as a security/mission variable rather than automatically counted as a safety breach; the no-action baseline is intended to reach that zone. Boundary violations would be counted as unsafe simulated states.

## 6. Metrics and assessment approach

The following measurements are collected and exported:

- **Mission completion:** Whether the actual simulated drone reaches its destination within the 320-step trial.
- **Mission disruption:** The no-action baseline succeeds while an attacked run does not.
- **Reported position error:** Euclidean difference between actual simulated position and reported position at each step.
- **Path deviation:** Euclidean difference between the current actual flight and the time-aligned baseline path; maximum deviation is reported.
- **Communication loss:** Number of steps in which the drone receives no fresh synthetic controller command.
- **Communication statistics:** Generated, delivered, dropped, delayed, stale-expired, and consecutive-missed message counts. Delayed messages can also appear in the expired category; counts are not all mutually exclusive.
- **Alert onset delay:** Steps from the injection time to the first monitoring alert. This is *not* detection-to-decision latency because the simulated countermeasure decision precedes injection.
- **Safety:** Number of steps violating modeled horizontal or altitude bounds.
- **Mission zone entry:** Whether the drone entered the protected facility boundary at any time during the run. **This is independent of reaching the exact final destination.**

Because no trained classifier and no independent labeled detection dataset are included, meaningful precision, recall, F1-score or false-positive rate **cannot be claimed**. A baseline with zero alerts is only one observation under idealized conditions.

## 7. Experimental results

The following results were generated by running the included deterministic Python code once per scenario. They are **synthetic model observations** and can be reproduced with `python run_experiments.py`.

| Scenario | Final status | Mission completed | Max path deviation (units) | Link loss (steps) | Entered restricted area | Safety violations |
|---|---|---:|---:|---:|---:|---:|
| No action | Completed | Yes | N/A | 0 | Yes | 0 |
| GPS spoofing | Diverted | No | 70.57 | 0 | No | 0 |
| Communication DoS | Timed Out | No | 243.00 | 85 | **Yes** | 0 |
| False telemetry | Timed Out | No | 431.54 | 0 | No | 0 |

Additional instrument readings: the GPS spoofing run produced a maximum synthetic position discrepancy of **72.11 units**; the false-telemetry run produced an average reported-speed discrepancy of **8.12 units** across the full run; the packet-based DoS condition produced **85 no-fresh-message steps**, **68 dropped messages**, **17 delayed messages**, **17 stale-expired messages**, and **235 delivered messages** out of **320 generated**. The delayed messages are the same messages later counted as stale-expired, so those columns should not be summed together. Alerts began at injection step 60 in each attacked condition, giving **0-step alert-onset delay** in this idealized detector. Since intervention selection was pre-scheduled, this **does not** establish any incident-response decision delay.

All three modeled interventions prevented baseline-equivalent **destination completion** under the fixed 320-step limit. **The DoS run still entered the restricted-area boundary** before it timed out, so it did *not* prevent every kind of modeled intrusion into the protected area. This represents **3 disruptions in 3 specifically designed, deterministic model trials**. It is *not* evidence of a 100% real-world effectiveness rate, nor a statistically representative sample of drone types or attack conditions.

Figures 5 and 6 show the simulated trajectories and the numerical maximum path deviations. Figure 7 shows the **cumulative synthetic message delivery, drops, delays and expirations** for the DoS scenario.

![Figure 5. Synthetic flight paths.](../results/flight_paths.png)

![Figure 6. Maximum trajectory deviations.](../results/path_deviation.png)

![Figure 7. Synthetic controller message events in communication DoS.](../results/communication_messages.png)

See `results/flight_paths.png` and `results/path_deviation.png` for trajectories and quantitative comparisons. Full raw measurements, including cumulative communication counters, appear in `data/monitoring.csv`, `data/paths.csv` and `data/summary.csv`.

## 8. Interpretation and discussion

GPS position corruption caused the virtual UAV to follow an incorrect flight trajectory and stop before the modeled facility destination. Communication denial caused a four-step grace period followed by a temporary hold, then the drone resumed after fresh commands returned. The delayed flight crossed the protected-zone boundary but failed to reach its exact destination before the deadline. This shows that mission completion and protected-zone entry must be assessed separately. False telemetry led to sustained slower progress. All conditions generated different observed paths and statuses even though the **mission-disruption** result was identical within this one model. This demonstrates why inspecting detailed measurements matters: a binary success/failure flag alone hides how an intervention affected the UAV.

The safety module observed no violations of the simplified operating rectangle/altitude bounds. This finding is narrow: the model does not include collision avoidance, real-world bystanders, debris, weather, physical aircraft dynamics, geolocation inaccuracies, or external communication effects. Therefore it cannot demonstrate safety of any real anti-drone action.

## 9. Validation and reproducibility

The repository provides a deterministic experiment runner, raw CSV results, PNG plots, and automated tests. Tests cover baseline success, attack-specific behavior, authorization/safety blocking, equal trial lengths, alert onset, simulated safety bounds, exact communication-message accounting, the five-missed-command timeout, and the DoS boundary-entry caveat. The included test suite passed **12/12 tests** when run as a headless Python unit-test suite. The graphical front end is intended for Windows/Pygame CE; it should be tested on the submission machine before the class demonstration.

Commands:

```text
py -m pip install -r requirements.txt
py -m unittest discover -s tests -v
py run_experiments.py
py main.py
```

## 10. Limitations and safety/legal boundaries

All three attack scenarios are **software data transformations** or synthetic controller messages operating on offline Python objects. The repository does not implement operational GNSS spoofing, jamming, unauthorized commands, real drone takeover, real network interception, or targeting logic. No third-party infrastructure is tested.

The simulated monitor has direct access to true model coordinates; realistic monitoring might require independent sensors and uncertain estimates. The control model uses chosen, simplified responses instead of verified autopilot behavior. The attack assumptions were tuned to illustrate distinguishable effects, so performance is not generalizable. A single deterministic run per condition supports only a controlled demonstration, not statistical conclusions. A future study should introduce variable flight paths, benign anomalies, realistic noise, randomized trials, independent threat labels, calibrated time units, and stronger safety models.

## 11. Conclusion

The five-module Python model meets the central educational goal of **simulating and evaluating three cyberattack effects** against a modeled unauthorized UAV while preserving a no-action baseline and an explicit decision/safety gate. Under the selected assumptions, all three scenarios disrupted modeled destination completion, with different effects on navigation, communication and movement. However, the communication-DoS flight **entered the restricted zone despite timing out**, so the mission-disruption result must not be interpreted as complete area protection. The project demonstrates a reproducible **simulation and assessment workflow**, not an operational counter-UAV capability.

## 12. Assignment reference and required final additions

Primary basis: AASTMT, *Cyber Physical Systems Security (CCY4301) Course Project Description: Cyberattack-Based Anti-Drone System*, Fall 2026, supplied 5-page project brief. This report follows its sections on goals, assumed scenario, five modules, three attack-effect choices, baseline comparison, decision workflow, performance, safety constraints and deliverables.

Before university submission, add **actual student names and IDs**, member responsibilities, screenshots captured from the GUI on your computer, any teacher-specific formatting, and the final 10–15 minute group presentation. Do not claim experiments that were not actually performed.
