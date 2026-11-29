"""Pygame CE GUI for the offline CPS anti-drone experiment.

Launch from this directory: py main.py
All information is synthetic; no radio transmissions or real drones.
"""
from __future__ import annotations

from simulation import SimulationRun, MAX_STEPS, ATTACK_START_STEP, DISPLAY_NAMES

WIDTH, HEIGHT, FPS = 1290, 730, 30
BG = (12, 21, 32)
PANEL = (24, 40, 56)
PANEL_DARK = (18, 32, 47)
WHITE = (232, 240, 248)
MUTED = (166, 187, 205)
BLUE = (65, 194, 247)
GREEN = (70, 207, 152)
AMBER = (251, 191, 88)
RED = (243, 111, 115)

BUTTONS = [
    ("none", "0  BASELINE", 20, 148),
    ("gps_spoofing", "1  GPS SPOOFING", 180, 200),
    ("dos", "2  COMM. DOS", 392, 173),
    ("false_telemetry", "3  FALSE TELEMETRY", 577, 228),
]
KEYS = {"0": "none", "1": "gps_spoofing", "2": "dos", "3": "false_telemetry"}


def main():
    try:
        import pygame
    except ImportError as exc:
        raise SystemExit("Install dependencies: py -m pip install -r requirements.txt") from exc

    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("CCY4301 | Cyberattack-Based Anti-Drone Simulator")
    font = pygame.font.SysFont("consolas", 17)
    tiny = pygame.font.SysFont("consolas", 15)
    title = pygame.font.SysFont("consolas", 24, bold=True)
    heading = pygame.font.SysFont("consolas", 17, bold=True)
    clock = pygame.time.Clock()

    baseline = SimulationRun("none")
    baseline.run_to_end()

    def create_run(scenario):
        if scenario == "none":
            return SimulationRun("none")
        return SimulationRun(
            scenario,
            baseline_history=baseline.monitoring.history,
            baseline_completed=baseline.result["mission_completed"],
        )

    experiment = create_run("none")
    paused = False
    button_rects = [(pygame.Rect(x, 76, w, 44), scenario, label)
                    for scenario, label, x, w in BUTTONS]

    def draw_text(message, x, y, color=WHITE, use_font=None):
        surface = (use_font or tiny).render(str(message), True, color)
        screen.blit(surface, (x, y))

    def draw():
        screen.fill(BG)
        draw_text("ANTI-DRONE  /  OFFLINE CPS SIMULATION", 23, 23, WHITE, title)
        draw_text("SYNTHETIC TRAINING MODEL  •  NOT A REAL COUNTER-UAV SYSTEM",
                  800, 30, MUTED, tiny)

        # Four test selectors, one run at a time.
        for rect, scenario, label in button_rects:
            selected = experiment.scenario == scenario
            pygame.draw.rect(screen, (33, 105, 154) if selected else (38, 55, 75),
                             rect, border_radius=7)
            pygame.draw.rect(screen, BLUE if selected else (62, 79, 98),
                             rect, 2, border_radius=7)
            draw_text(label, rect.x + 12, rect.y + 12, WHITE, font)

        # Flight map, reference route, restricted area and actual path.
        map_rect = pygame.Rect(20, 145, 930, 520)
        pygame.draw.rect(screen, PANEL_DARK, map_rect, border_radius=9)
        for gx in range(40, 950, 40):
            pygame.draw.line(screen, (31, 48, 63), (gx, 150), (gx, 659))
        for gy in range(160, 660, 40):
            pygame.draw.line(screen, (31, 48, 63), (25, gy), (945, gy))
        facility = pygame.Rect(760, 145, 120, 150)
        pygame.draw.rect(screen, (93, 43, 54), facility, border_radius=5)
        pygame.draw.rect(screen, RED, facility, 2, border_radius=5)
        draw_text("RESTRICTED", 766, 164, WHITE, tiny)
        draw_text("FACILITY", 777, 184, WHITE, tiny)
        pygame.draw.line(screen, GREEN, (50, 200), (800, 200), 2)
        pygame.draw.circle(screen, GREEN, (800, 200), 7, 2)

        drone = experiment.drone
        if len(drone.flight_path) > 1:
            pygame.draw.lines(screen, BLUE, False,
                              [(round(x), round(y)) for x, y in drone.flight_path], 3)
        dx, dy = round(drone.x), round(drone.y)
        pygame.draw.circle(screen, BLUE, (dx, dy), 13)
        pygame.draw.line(screen, WHITE, (dx-9, dy-9), (dx+9, dy+9), 2)
        pygame.draw.line(screen, WHITE, (dx-9, dy+9), (dx+9, dy-9), 2)
        draw_text("GREEN = BASELINE ROUTE   BLUE = CURRENT PATH", 34, 638, MUTED, tiny)

        # Visible phase and communication condition help explain DoS behavior.
        if experiment.scenario == "none":
            phase = "BASELINE / NO ATTACK"
        elif experiment.step < ATTACK_START_STEP:
            phase = "BEFORE ATTACK"
        else:
            phase = "SIMULATED ATTACK ACTIVE" if experiment.attacks.active_attack != "none" else "ACTION BLOCKED"
        if experiment.result is not None:
            phase = "TRIAL FINISHED"
        draw_text(f"STEP {experiment.step:3d}/{MAX_STEPS}  |  {phase}", 28, 673,
                  GREEN if experiment.result else AMBER, font)
        draw_text("0-3: SELECT   SPACE: PAUSE   R: RESTART   ESC: EXIT",
                  480, 676, MUTED, tiny)

        # Right-side monitoring and decision panel.
        side = pygame.Rect(965, 145, 305, 520)
        pygame.draw.rect(screen, PANEL, side, border_radius=9)
        report = experiment.monitoring.get_latest_report()
        decision = experiment.decision_system.get_latest_decision()
        attacks = experiment.attacks
        result = experiment.result
        link_ok = report is None or report["communication_ok"]

        rows = [
            ("MONITORING", None),
            (f"Mission: {drone.mission_status}", WHITE),
            (f"Position: ({drone.x:.1f}, {drone.y:.1f})", MUTED),
            (f"Actual speed: {drone.actual_speed:.2f}", MUTED),
            (f"GPS error: {report['position_error'] if report else 0}", MUTED),
            (f"Speed error: {report['speed_error'] if report else 0}", MUTED),
            (f"Link: {'OK' if link_ok else 'LOST'}", GREEN if link_ok else RED),
            (f"Alerts: {len(report['alerts']) if report else 0}", MUTED),
            ("", MUTED),
            ("CONTROLLER MESSAGES", None),
            (f"Sent:      {attacks.messages_sent:4d}", MUTED),
            (f"Delivered: {attacks.messages_delivered:4d}", GREEN),
            (f"Dropped:   {attacks.messages_dropped:4d}", RED if attacks.messages_dropped else MUTED),
            (f"Delayed:   {attacks.messages_delayed:4d}", AMBER if attacks.messages_delayed else MUTED),
            (f"Expired:   {attacks.messages_expired:4d}", AMBER if attacks.messages_expired else MUTED),
            (f"Missed in a row: {drone.missed_commands}", RED if drone.missed_commands >= 5 else MUTED),
            ("", MUTED),
            ("DECISION", None),
            (f"Scenario: {DISPLAY_NAMES[experiment.scenario]}", WHITE),
            (f"Approved: {decision['approved'] if decision else 'pending'}", MUTED),
            ("", MUTED),
            ("EVALUATION", None),
            (f"Mission complete: {result['mission_completed'] if result else '--'}", MUTED),
            (f"Entered zone: {result['restricted_area_entered'] if result else '--'}", AMBER),
            (f"Path deviation: {result['maximum_path_deviation'] if result else '--'}", MUTED),
            (f"Model safety: {'PASS' if result['safe'] else 'FAIL'}" if result else "Model safety: --",
             GREEN if result and result['safe'] else MUTED),
        ]
        for i, (label, color) in enumerate(rows):
            if not label:
                continue
            # Fit all 26 lines inside the side panel.
            draw_text(label, 979, 156 + i * 19,
                      BLUE if color is None else color,
                      heading if color is None else tiny)

        if paused and result is None:
            draw_text("PAUSED", 28, 700, AMBER, tiny)
        pygame.display.flip()

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE:
                    paused = not paused
                elif event.key == pygame.K_r:
                    experiment, paused = create_run(experiment.scenario), False
                else:
                    pressed = pygame.key.name(event.key)
                    if pressed in KEYS:
                        experiment, paused = create_run(KEYS[pressed]), False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                for rect, scenario, _ in button_rects:
                    if rect.collidepoint(event.pos):
                        experiment, paused = create_run(scenario), False
                        break
        if not paused and experiment.result is None:
            experiment.step_once()
            if experiment.result is not None:
                print(f"\n{experiment.scenario}: {experiment.result}")
        draw()
        clock.tick(FPS)
    pygame.quit()


if __name__ == "__main__":
    main()
