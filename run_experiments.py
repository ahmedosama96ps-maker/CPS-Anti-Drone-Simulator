"""Run all synthetic scenarios and export reproducible observations/results."""
from __future__ import annotations
import csv
from pathlib import Path
from simulation import run_suite, DISPLAY_NAMES


def export(out_dir="data", graph_dir="results") -> list:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import pandas as pd

    out_dir = Path(out_dir)
    graph_dir = Path(graph_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    graph_dir.mkdir(parents=True, exist_ok=True)
    runs = run_suite()
    pd.DataFrame([r.result for r in runs]).to_csv(out_dir / "summary.csv", index=False)

    detailed = []
    paths = []
    for run in runs:
        for report in run.monitoring.history:
            detailed.append({
                "scenario": run.scenario,
                "step": report["step"],
                "actual_x": report["actual_position"][0],
                "actual_y": report["actual_position"][1],
                "reported_x": report["reported_position"][0],
                "reported_y": report["reported_position"][1],
                "position_error": report["position_error"],
                "nominal_speed": report["nominal_speed"],
                "reported_speed": report["reported_speed"],
                "actual_speed": report["actual_speed"],
                "speed_error": report["speed_error"],
                "communication_ok": report["communication_ok"],
                "mission_status": report["mission_status"],
                "alerts": "; ".join(report["alerts"]),
                "messages_sent": report["messages_sent"],
                "messages_delivered": report["messages_delivered"],
                "messages_dropped": report["messages_dropped"],
                "messages_delayed": report["messages_delayed"],
                "messages_expired": report["messages_expired"],
                "consecutive_missed_commands": report["consecutive_missed_commands"],
            })
        for step, (x,y) in enumerate(run.drone.flight_path):
            paths.append({"scenario":run.scenario,"step":step,"x":x,"y":y})
    pd.DataFrame(detailed).to_csv(out_dir / "monitoring.csv", index=False)
    pd.DataFrame(paths).to_csv(out_dir / "paths.csv", index=False)

    plt.figure(figsize=(10, 5.4))
    for run in runs:
        xy = run.drone.flight_path
        plt.plot([p[0] for p in xy], [p[1] for p in xy],
                 label=DISPLAY_NAMES[run.scenario], linewidth=2)
    plt.axvspan(760, 880, alpha=.08, label="Restricted x-range")
    plt.scatter([800], [200], marker="x", s=90, label="Mission destination")
    plt.gca().invert_yaxis()
    plt.xlabel("Horizontal simulator units")
    plt.ylabel("Vertical simulator units")
    plt.title("Synthetic UAV paths (one deterministic trial per scenario)")
    plt.legend(loc="best", fontsize=8)
    plt.grid(alpha=.2)
    plt.tight_layout()
    plt.savefig(graph_dir / "flight_paths.png", dpi=170)
    plt.close()

    plt.figure(figsize=(9, 5))
    attacks = runs[1:]
    labels = [DISPLAY_NAMES[r.scenario] for r in attacks]
    values = [r.result["maximum_path_deviation"] for r in attacks]
    bars = plt.bar(labels, values)
    plt.ylabel("Maximum deviation from baseline (simulator units)")
    plt.title("Observed path deviation in synthetic experiments")
    for b,v in zip(bars,values):
        plt.text(b.get_x()+b.get_width()/2, v+2, f"{v:.1f}", ha="center", fontsize=9)
    plt.ylim(0, max(values)*1.2)
    plt.tight_layout()
    plt.savefig(graph_dir / "path_deviation.png", dpi=170)
    plt.close()

    # Export a dedicated communication-delivery figure for the revised DoS model.
    dos = next(r for r in runs if r.scenario == "dos")
    plt.figure(figsize=(9, 5))
    metrics = [
        ("messages_delivered", "Delivered"),
        ("messages_dropped", "Dropped"),
        ("messages_delayed", "Delayed"),
        ("messages_expired", "Expired"),
    ]
    steps = [r["step"] for r in dos.monitoring.history]
    for field, label in metrics:
        plt.plot(steps, [r[field] for r in dos.monitoring.history], label=label, linewidth=2)
    plt.axvspan(60, 145, color="grey", alpha=0.14, label="Simulated DoS window")
    plt.xlabel("Simulation step")
    plt.ylabel("Cumulative synthetic controller messages")
    plt.title("Message delivery, loss and delay in simulated communication DoS")
    plt.legend(loc="upper left")
    plt.grid(alpha=0.2)
    plt.tight_layout()
    plt.savefig(graph_dir / "communication_messages.png", dpi=170)
    plt.close()
    return runs


if __name__ == "__main__":
    for run in export():
        print(f"{run.scenario:17} status={run.drone.mission_status:10} "
              f"disrupted={str(run.result['mission_disrupted']):5} "
              f"deviation={run.result['maximum_path_deviation']}")
    print("Saved CSV files in data/ and graphs in results/.")
