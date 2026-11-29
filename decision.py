"""Rule-based selection/authorization of preapproved simulated effects."""
from __future__ import annotations


class DecisionSystem:
    def __init__(self) -> None:
        self.allowed_attacks = {
            "gps_spoofing": "Cause inconsistent navigation data and route deviation",
            "dos": "Temporarily remove simulated command/telemetry availability",
            "false_telemetry": "Cause an inappropriate speed-reduction response",
        }
        self.history: list[dict] = []

    def decide(self, requested_attack: str, threat_detected: bool,
               authorized: bool, safe: bool, step: int = 0) -> dict:
        """Returns a decision record; all checks are simulated rule inputs."""
        decision = {
            "step": step,
            "requested_attack": requested_attack,
            "selected_attack": None,
            "approved": False,
            "reason": "",
            "intended_effect": "No intervention",
            "observed_outcome": None,
        }
        if requested_attack == "none":
            decision["reason"] = "No-action baseline"
        elif not threat_detected:
            decision["reason"] = "No simulated unauthorized threat"
        elif requested_attack not in self.allowed_attacks:
            decision["reason"] = "Unknown scenario"
        elif not authorized:
            decision["reason"] = "Scenario not authorized"
        elif not safe:
            decision["reason"] = "Scenario blocked by safety policy"
        else:
            decision.update(
                approved=True,
                selected_attack=requested_attack,
                intended_effect=self.allowed_attacks[requested_attack],
                reason="Approved synthetic effect",
            )
        self.history.append(decision)
        return decision

    def finalize(self, mission_status: str, mission_disrupted: bool | None) -> None:
        if self.history:
            self.history[-1]["observed_outcome"] = {
                "mission_status": mission_status,
                "mission_disrupted": mission_disrupted,
            }

    def get_latest_decision(self) -> dict | None:
        return self.history[-1] if self.history else None

    def reset(self) -> None:
        self.history.clear()
