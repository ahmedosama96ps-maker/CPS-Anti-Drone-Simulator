"""Quantitative per-run assessment with explicit metric definitions."""
from __future__ import annotations
import math


class EvaluationSystem:
    def __init__(self) -> None:
        self.results: list[dict] = []

    def evaluate(self, monitoring_history: list[dict], mission_completed: bool,
                 attack_name: str = "none", baseline_history: list[dict] | None = None,
                 baseline_completed: bool | None = None,
                 attack_start_step: int | None = None,
                 safety_violations: int = 0,
                 mission_status: str = "Unknown",
                 restricted_area_entered: bool = False,
                 decision_step: int | None = None) -> dict:
        if not monitoring_history:
            raise ValueError("No monitoring data available")

        position_errors = [r["position_error"] for r in monitoring_history]
        speed_errors = [r["speed_error"] for r in monitoring_history]
        comm_loss = sum(not r["communication_ok"] for r in monitoring_history)
        alerted = [r["step"] for r in monitoring_history if r["alerts"]]

        deviations = []
        if baseline_history is not None:
            if len(baseline_history) != len(monitoring_history):
                raise ValueError("Baseline and experiment must use equal-length steps")
            for current, baseline in zip(monitoring_history, baseline_history):
                deviations.append(math.dist(
                    current["actual_position"], baseline["actual_position"]
                ))

        # The chosen action precedes the anomaly in this demonstration.
        # Alert onset delay is NOT a threat-detection-to-decision latency.
        alert_onset_delay_steps = None
        if attack_start_step is not None:
            after = [s for s in alerted if s >= attack_start_step]
            if after:
                alert_onset_delay_steps = min(after) - attack_start_step

        mission_disrupted = None
        if attack_name != "none" and baseline_completed is True:
            mission_disrupted = not mission_completed

        result = {
            "attack": attack_name,
            "mission_status": mission_status,
            "mission_completed": mission_completed,
            "mission_disrupted": mission_disrupted,
            "restricted_area_entered": restricted_area_entered,
            "average_position_error": round(sum(position_errors)/len(position_errors), 2),
            "maximum_position_error": round(max(position_errors), 2),
            "average_speed_error": round(sum(speed_errors)/len(speed_errors), 2),
            "maximum_path_deviation": round(max(deviations), 2) if deviations else None,
            "communication_loss_steps": comm_loss,
            "alerted_steps": len(alerted),
            "alert_onset_delay_steps": alert_onset_delay_steps,
            "decision_step": decision_step,
            "safety_violations": safety_violations,
            "safe": safety_violations == 0,
            "observation_steps": len(monitoring_history),
        }
        self.results.append(result)
        return result

    def get_summary(self) -> dict:
        attacks = [r for r in self.results if r["attack"] != "none"]
        comparable = [r for r in attacks if r["mission_disrupted"] is not None]
        return {
            "total_experiments": len(self.results),
            "attack_experiments": len(attacks),
            "mission_completion_rate": (
                round(100*sum(r["mission_completed"] for r in attacks)/len(attacks), 2)
                if attacks else None
            ),
            "mission_disruption_rate": (
                round(100*sum(r["mission_disrupted"] for r in comparable)/len(comparable), 2)
                if comparable else None
            ),
        }

    def reset(self) -> None:
        self.results.clear()
