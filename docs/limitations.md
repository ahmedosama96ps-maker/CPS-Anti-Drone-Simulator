# Limitations, Safety, and Research Integrity

1. **Software only.** The attack simulator manipulates synthetic Python messages and sensor values. There are no transmitted packets, radio signals, operational exploitation steps, real GNSS effects, or connections to drones.
2. **No real UAV fidelity.** The controller, contingency modes, sensor trust, and timing are educational abstractions. Real UAVs differ and may respond differently.
3. **Synthetic coordinate units.** Distances and speed are simulator units; no conversion to metres, seconds, or physical performance is claimed.
4. **Simulator ground truth.** The monitoring module can compare reported coordinates with actual simulated coordinates. Real defenders might not have such an independent reference.
5. **Protected-zone entry is not the same as mission completion.** Under the current packet-loss model the DoS run fails to reach its exact destination before the deadline yet enters the restricted boundary. Therefore a "mission disrupted" label does not mean the protected area was successfully defended.
6. **One deterministic trial per condition.** The included measurements establish reproducibility, not probabilistic attack effectiveness. No meaningful confidence intervals or real-world success probabilities can be inferred.
6. **Predefined threat and permission policy.** A rule marks the UAV unauthorized if the scenario says it is and its destination is inside the facility. Authorization is a software gate; no legal approval is implied.
7. **Decision occurs before the anomaly.** The demonstrated decision is manually selected and preapproved at the start of an attack condition. Therefore, actual **detection-to-decision latency is not measured**. We report only alert-onset delay from injection step.
8. **Alert rates are not validated classifier rates.** No training, testing, independent labels, or confusion matrix is implemented. The zero-alert baseline does not establish a real-world false-positive rate.
9. **Safety check scope.** Boundary and altitude limits are modeled, but collision dynamics, bystanders, environmental effects, and physical risk are not simulated.
10. **No autonomous retargeting.** The user chooses one of three approved scenarios per experiment. The system does not select real countermeasures or target real drones.
11. **Academic interpretation.** Any report or presentation must describe results as *synthetic*, reference the no-action baseline, and identify assumptions clearly.

## Future work (not present in this repository)

- Repeated independent stochastic trials with noise and different trajectories
- Independent threat labels and realistic detection/false-alarm evaluation
- Better physical flight model and safety envelopes
- Proper clock-based event logging and decision-latency measurement
- Unit tests for all GUI interactions and automated screen captures
