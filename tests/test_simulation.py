"""The suite verifies model behavior, not real-world counter-UAV efficacy."""
import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from simulation import SimulationRun, run_suite, MAX_STEPS
from decision import DecisionSystem
from attacks import AttackSimulator
from drone import Drone


class TestSimulation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runs = {r.scenario: r for r in run_suite()}

    def test_four_runs_have_equal_length(self):
        for run in self.runs.values():
            self.assertEqual(len(run.monitoring.history), MAX_STEPS)
            self.assertEqual(len(run.drone.flight_path), MAX_STEPS + 1)

    def test_baseline_reaches_facility(self):
        base = self.runs["none"]
        self.assertTrue(base.result["mission_completed"])
        self.assertTrue(base.result["restricted_area_entered"])
        self.assertEqual(base.result["alerted_steps"], 0)

    def test_gps_spoofing_affects_readings_and_trajectory(self):
        run = self.runs["gps_spoofing"]
        self.assertGreater(run.result["maximum_position_error"], 20)
        self.assertGreater(run.result["maximum_path_deviation"], 0)
        self.assertFalse(run.result["mission_completed"])
        self.assertEqual(run.drone.mission_status, "Diverted")

    def test_dos_causes_temporary_hold_then_resumes(self):
        run = self.runs["dos"]
        self.assertEqual(run.result["communication_loss_steps"], 85)
        self.assertFalse(run.monitoring.history[60]["communication_ok"])
        self.assertTrue(run.monitoring.history[145]["communication_ok"])
        self.assertFalse(run.result["mission_completed"])
        self.assertGreater(run.drone.x, 230)

    def test_dos_message_accounting(self):
        run = self.runs["dos"]
        stats = run.result
        self.assertEqual(stats["messages_sent"], MAX_STEPS)
        self.assertEqual(stats["messages_dropped"], 68)
        self.assertEqual(stats["messages_delayed"], 17)
        self.assertEqual(stats["messages_expired"], 17)
        self.assertEqual(stats["messages_delivered"], 235)
        self.assertEqual(stats["messages_delivered"] + stats["messages_dropped"]
                         + stats["messages_expired"], stats["messages_sent"])

    def test_dos_holding_after_five_missed_commands(self):
        run = self.runs["dos"]
        history = run.monitoring.history
        self.assertTrue(history[64]["mission_status"] == "In Progress")
        self.assertEqual(history[65]["mission_status"], "Holding")
        self.assertEqual(run.drone.command_timeout_steps, 5)
        self.assertEqual(history[146]["mission_status"], "In Progress")

    def test_zone_entry_is_distinct_from_mission_completion(self):
        # The updated DoS run misses the destination but DOES enter the zone.
        # We must report this honestly rather than implying full protection.
        run = self.runs["dos"]
        self.assertFalse(run.result["mission_completed"])
        self.assertTrue(run.result["restricted_area_entered"])

    def test_false_telemetry_slows_drone_without_link_loss(self):
        run = self.runs["false_telemetry"]
        self.assertGreater(run.result["average_speed_error"], 0)
        self.assertEqual(run.result["communication_loss_steps"], 0)
        self.assertLess(run.drone.x, self.runs["dos"].drone.x)
        self.assertFalse(run.result["mission_completed"])

    def test_safety_checks_prevent_unapproved_attack(self):
        d = DecisionSystem()
        for threat,auth,safe in [(False,True,True),(True,False,True),(True,True,False)]:
            choice = d.decide("gps_spoofing", threat, auth, safe)
            self.assertFalse(choice["approved"])
            a = AttackSimulator()
            a.activate(choice, 60)
            self.assertEqual(a.active_attack, "none")

    def test_all_runs_stay_inside_safety_boundary(self):
        for run in self.runs.values():
            self.assertTrue(run.result["safe"])
            self.assertEqual(run.result["safety_violations"], 0)

    def test_detection_alert_onset_after_activation(self):
        for name in ("gps_spoofing", "dos", "false_telemetry"):
            run = self.runs[name]
            self.assertEqual(run.result["alert_onset_delay_steps"], 0)
            self.assertEqual(run.result["decision_step"], 60)

    def test_attack_modules_are_abstract_only(self):
        # Attack API operates on a Python Drone instance, never addresses,
        # networks, radios, equipment, or third-party systems.
        drone = Drone()
        result = AttackSimulator().apply(drone, 0)
        self.assertEqual(set(result), {
            "reported_position", "reported_speed", "communication_ok"
        })


if __name__ == "__main__":
    unittest.main()
