"""Monitor simulator truth versus synthetic reported state.

Ground-truth position is provided by the simulator; a real system would need
independent reference sensing. Do not interpret this as field detection.
"""
from __future__ import annotations
import math


class MonitoringSystem:
    def __init__(self) -> None:
        self.history: list[dict] = []
        self.gps_threshold = 20.0
        self.speed_threshold = 2.0

    def identify_threat(self, drone, authorized: bool = False) -> bool:
        """Rule: unauthorized planned destination inside the restricted facility."""
        return (not authorized and 760 <= drone.target_x <= 880
                and 145 <= drone.target_y <= 295)

    def monitor(self, drone, reported_position=None, reported_speed=None,
                communication_ok: bool = True, mission_status: str | None = None,
                step: int | None = None) -> dict:
        actual = (drone.x, drone.y)
        reported_position = actual if reported_position is None else reported_position
        reported_speed = drone.speed if reported_speed is None else reported_speed
        position_error = math.dist(actual, reported_position)
        speed_error = abs(drone.speed - reported_speed)
        alerts = []
        if position_error > self.gps_threshold:
            alerts.append("GPS INCONSISTENCY")
        if speed_error > self.speed_threshold:
            alerts.append("SPEED TELEMETRY ANOMALY")
        if not communication_ok:
            alerts.append("COMMUNICATION UNAVAILABLE")
        record = {
            "step": len(self.history) if step is None else step,
            "actual_position": actual,
            "reported_position": tuple(reported_position),
            "position_error": round(position_error, 3),
            "nominal_speed": drone.speed,
            "actual_speed": drone.actual_speed,
            "reported_speed": reported_speed,
            "speed_error": round(speed_error, 3),
            "altitude": drone.altitude,
            "communication_ok": communication_ok,
            "mission_status": mission_status or drone.mission_status,
            "alerts": alerts,
        }
        self.history.append(record)
        return record

    def get_latest_report(self) -> dict | None:
        return self.history[-1] if self.history else None

    def reset(self) -> None:
        self.history.clear()
