"""Simplified, entirely virtual 2D drone; coordinates are abstract units."""
import math

class Drone:
    def __init__(self):
        self.x = 50.0
        self.y = 200.0
        self.speed = 3.0
        self.actual_speed = 0.0
        self.altitude = 50.0
        self.battery_level = 100.0
        self.target_x = 800.0
        self.target_y = 200.0
        self.arrival_tolerance = 10.0
        self.mission_status = "In Progress"
        self.flight_path = [(self.x, self.y)]

        # A few missed commands are tolerated; prolonged loss triggers Holding.
        self.missed_commands = 0
        self.command_timeout_steps = 5

    def distance_to_target(self):
        return math.hypot(self.target_x - self.x, self.target_y - self.y)

    def inside_restricted_area(self):
        return 760 <= self.x <= 880 and 145 <= self.y <= 295

    def move(self, reported_position=None, reported_speed=None,
             communication_ok=True):
        if self.mission_status in ("Completed", "Diverted", "Timed Out"):
            self.actual_speed = 0.0
            self.flight_path.append((self.x, self.y))
            return

        # The controller sends one simulated message each step.
        if communication_ok:
            self.missed_commands = 0
            if self.mission_status == "Holding":
                self.mission_status = "In Progress"
        else:
            self.missed_commands += 1
            if self.missed_commands >= self.command_timeout_steps:
                self.mission_status = "Holding"
                self.actual_speed = 0.0
                self.flight_path.append((self.x, self.y))
                return

        # Until the timeout, use the last mission instructions to navigate.
        nav_x, nav_y = (
            reported_position if reported_position is not None
            else (self.x, self.y)
        )
        dx = self.target_x - nav_x
        dy = self.target_y - nav_y
        perceived_distance = math.hypot(dx, dy)

        if perceived_distance <= self.arrival_tolerance:
            self.mission_status = (
                "Completed" if self.distance_to_target() <= self.arrival_tolerance
                else "Diverted"
            )
            self.actual_speed = 0.0
            self.flight_path.append((self.x, self.y))
            return

        effective_speed = self.speed
        if reported_speed is not None and reported_speed > self.speed:
            effective_speed = self.speed * self.speed / reported_speed

        step_distance = min(effective_speed, perceived_distance)
        previous = (self.x, self.y)
        self.x += (dx / perceived_distance) * step_distance
        self.y += (dy / perceived_distance) * step_distance
        self.actual_speed = math.dist(previous, (self.x, self.y))
        self.flight_path.append((self.x, self.y))

        if self.distance_to_target() <= self.arrival_tolerance:
            self.mission_status = "Completed"
