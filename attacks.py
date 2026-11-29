"""Software-only simulated cyber effects, including individual command messages."""

class AttackSimulator:
    def __init__(self):
        self.active_attack = "none"
        self.start_step = None
        self.gps_offset = (60.0, 40.0)
        self.telemetry_offset = 10.0
        self.dos_duration_steps = 85

        # Simulated controller messages (NOT real network traffic)
        self.pending_messages = []
        self.messages_sent = 0
        self.messages_delivered = 0
        self.messages_dropped = 0
        self.messages_delayed = 0
        self.messages_expired = 0
        self.max_message_age = 5

    def activate(self, decision, step):
        if decision.get("approved"):
            self.active_attack = decision["selected_attack"]
            self.start_step = step
        else:
            self.reset()

    def _deliver_command(self, step):
        """Send one synthetic controller command; return whether a fresh one arrived."""
        packet = {
            "id": self.messages_sent + 1,
            "command": "CONTINUE_MISSION",
            "sent_at": step,
            "deliver_at": step,
        }
        self.messages_sent += 1

        under_dos = (
            self.active_attack == "dos"
            and self.start_step is not None
            and self.start_step <= step < self.start_step + self.dos_duration_steps
        )

        if under_dos:
            # Synthetic DoS: 4 out of 5 messages vanish; the remaining
            # message is delayed so long that it becomes outdated.
            if (step - self.start_step) % 5 == 0:
                packet["deliver_at"] += 90
                self.pending_messages.append(packet)
                self.messages_delayed += 1
            else:
                self.messages_dropped += 1
        else:
            self.pending_messages.append(packet)

        arrived = []
        waiting = []
        for message in self.pending_messages:
            if message["deliver_at"] <= step:
                arrived.append(message)
            else:
                waiting.append(message)
        self.pending_messages = waiting

        fresh = [
            message for message in arrived
            if step - message["sent_at"] <= self.max_message_age
        ]
        self.messages_delivered += len(fresh)
        self.messages_expired += len(arrived) - len(fresh)
        return len(fresh) > 0

    def apply(self, drone, step):
        # Communication health is *derived* from arriving command messages.
        communication_ok = self._deliver_command(step)
        data = {
            "reported_position": (drone.x, drone.y),
            "reported_speed": drone.speed,
            "communication_ok": communication_ok,
        }
        if self.start_step is None or step < self.start_step:
            return data

        if self.active_attack == "gps_spoofing":
            data["reported_position"] = (
                drone.x + self.gps_offset[0],
                drone.y + self.gps_offset[1],
            )
        elif self.active_attack == "false_telemetry":
            data["reported_speed"] = drone.speed + self.telemetry_offset
        return data

    def reset(self):
        self.active_attack = "none"
        self.start_step = None
        self.pending_messages.clear()
        self.messages_sent = 0
        self.messages_delivered = 0
        self.messages_dropped = 0
        self.messages_delayed = 0
        self.messages_expired = 0
