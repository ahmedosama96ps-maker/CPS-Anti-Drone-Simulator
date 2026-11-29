"""Shared deterministic experiment engine for GUI, CLI, and unit tests."""
from __future__ import annotations
from drone import Drone
from monitoring import MonitoringSystem
from decision import DecisionSystem
from attacks import AttackSimulator
from evaluation import EvaluationSystem

MAX_STEPS = 320
ATTACK_START_STEP = 60
SCENARIOS = ("none", "gps_spoofing", "dos", "false_telemetry")
DISPLAY_NAMES = {
    "none": "Normal flight (baseline)",
    "gps_spoofing": "GPS spoofing",
    "dos": "Communication DoS",
    "false_telemetry": "False telemetry",
}


class SimulationRun:
    """One no-action or one selected intervention with identical initial state."""
    def __init__(self, scenario: str, baseline_history=None,
                 baseline_completed=None, max_steps: int = MAX_STEPS):
        if scenario not in SCENARIOS:
            raise ValueError(f"Unknown scenario: {scenario}")
        self.scenario = scenario
        self.max_steps = max_steps
        self.step = 0
        self.drone = Drone()
        self.monitoring = MonitoringSystem()
        self.decision_system = DecisionSystem()
        self.attacks = AttackSimulator()
        self.evaluation = EvaluationSystem()
        self.baseline_history = baseline_history
        self.baseline_completed = baseline_completed
        self.result = None
        self.safety_violations = 0
        self.restricted_area_entered = False

    def step_once(self) -> dict | None:
        if self.result is not None:
            return self.result
        if self.step == 0 and self.scenario == "none":
            self.decision_system.decide("none", True, True, True, step=0)
        if self.step == ATTACK_START_STEP and self.scenario != "none":
            safety_check = (
                0 <= self.drone.x <= 900
                and 0 <= self.drone.y <= 500
                and 10 <= self.drone.altitude <= 120
            )
            selection = self.decision_system.decide(
                requested_attack=self.scenario,
                threat_detected=self.monitoring.identify_threat(self.drone, authorized=False),
                authorized=True,        # preapproved offline scenario only
                safe=safety_check,
                step=self.step,
            )
            self.attacks.activate(selection, self.step)

        data = self.attacks.apply(self.drone, self.step)
        report = self.monitoring.monitor(
            self.drone, **data,
            mission_status=self.drone.mission_status,
            step=self.step,
        )
        # Capture aggregate message counters at this instant. These are
        # simulated controller messages, never actual packets or RF signals.
        report.update({
            "messages_sent": self.attacks.messages_sent,
            "messages_delivered": self.attacks.messages_delivered,
            "messages_dropped": self.attacks.messages_dropped,
            "messages_delayed": self.attacks.messages_delayed,
            "messages_expired": self.attacks.messages_expired,
            "consecutive_missed_commands": self.drone.missed_commands,
        })
        self.drone.move(**data)
        self.restricted_area_entered |= self.drone.inside_restricted_area()
        if not (
            0 <= self.drone.x <= 900
            and 0 <= self.drone.y <= 500
            and 10 <= self.drone.altitude <= 120
        ):
            self.safety_violations += 1
        self.step += 1
        if self.step >= self.max_steps:
            self.finish()
        return self.result

    def finish(self) -> dict:
        if self.result is not None:
            return self.result
        if self.step < self.max_steps:
            raise RuntimeError("Cannot finalize an experiment before its time limit")
        if self.drone.mission_status in ("In Progress", "Holding"):
            self.drone.mission_status = "Timed Out"
        decision = self.decision_system.get_latest_decision()
        self.result = self.evaluation.evaluate(
            monitoring_history=self.monitoring.history,
            mission_completed=self.drone.mission_status == "Completed",
            mission_status=self.drone.mission_status,
            attack_name=self.scenario,
            baseline_history=self.baseline_history,
            baseline_completed=self.baseline_completed,
            attack_start_step=(ATTACK_START_STEP if self.scenario != "none" else None),
            safety_violations=self.safety_violations,
            restricted_area_entered=self.restricted_area_entered,
            decision_step=(decision["step"] if decision is not None else None),
        )
        self.result.update({
            "messages_sent": self.attacks.messages_sent,
            "messages_delivered": self.attacks.messages_delivered,
            "messages_dropped": self.attacks.messages_dropped,
            "messages_delayed": self.attacks.messages_delayed,
            "messages_expired": self.attacks.messages_expired,
            "command_timeout_steps": self.drone.command_timeout_steps,
        })
        self.decision_system.finalize(
            self.drone.mission_status, self.result["mission_disrupted"]
        )
        return self.result

    def run_to_end(self) -> dict:
        while self.result is None:
            self.step_once()
        return self.result


def run_suite():
    baseline = SimulationRun("none")
    baseline.run_to_end()
    runs = [baseline]
    for scenario in SCENARIOS[1:]:
        run = SimulationRun(
            scenario,
            baseline_history=baseline.monitoring.history,
            baseline_completed=baseline.result["mission_completed"],
        )
        run.run_to_end()
        runs.append(run)
    return runs
