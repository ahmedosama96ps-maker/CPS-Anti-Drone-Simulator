# Classroom Demo and Presentation Guide (10-15 minutes)

This is an outline, not a claim that a presentation was delivered.

| Time | Topic | Demo / evidence |
|---|---|---|
| 0:00-1:30 | Project problem and protected area | Explain why an unauthorized UAV is modeled and why software-only simulation is required |
| 1:30-3:00 | Five-module CPS architecture | Show `architecture-and-flowcharts.md` and name each Python module |
| 3:00-4:30 | No-action baseline | Launch `py main.py`, choose 0, show the reference route |
| 4:30-6:30 | Synthetic GPS spoofing | Choose 1, explain wrong GPS estimate and route deviation |
| 6:30-8:30 | Simulated communication loss | Choose 2, show sent/delivered/dropped/delayed/expired message counters; demonstrate holding after five missed commands and fresh-message recovery |
| 8:30-10:30 | False telemetry | Choose 3, demonstrate continuous slowdown rather than loss of communication |
| 10:30-12:00 | Decision system and safety | Explain preapproved action, policy checks, and event log |
| 12:00-13:30 | Evaluation | Open `results/flight_paths.png`, `results/path_deviation.png`, `results/communication_messages.png`, and `data/summary.csv`; explain why timed out and entering the restricted area are different outcomes |
| 13:30-15:00 | Limitations and questions | Explain synthetic units, model assumptions, lack of real radio/UAV effects |

## Demo checklist

- Before presenting, install dependencies on the demo machine (`py -m pip install -r requirements.txt`).
- Run automated tests (`py -m unittest discover -s tests -v`).
- Run the batch generator (`py run_experiments.py`) and check output images.
- Test the GUI (`py main.py`) and verify buttons, no-action baseline, three attack scenarios, and reset.
- Explain that the observed attack results are deterministic **simulation outcomes**, not real drone performance.
- Keep a backup of exported PNG graphs if the GUI fails on the projector.
