# System Architecture and Attack Flowcharts

The figures below are **Mermaid** diagrams. GitHub renders them directly in this Markdown file. They are editable source diagrams, rather than screenshots.

## System architecture

```mermaid
flowchart TD
    A[Scenario: unauthorized UAV approaching restricted facility] --> D[Drone Simulator: drone.py]
    D --> M[Monitoring: monitoring.py]
    M --> T[Threat status and observed state]
    T --> C{Decision: decision.py\nApproved and safe?}
    C -->|No| N[No synthetic intervention / log decision]
    C -->|Yes| S[Attack-effect simulator: attacks.py]
    S --> F[Modified data or communication status]
    F --> D
    D --> E[Safety and evaluation: evaluation.py]
    M --> E
    C --> E
    N --> E
    E --> R[CSV and plots: run_experiments.py]
    E --> G[Pygame display: main.py]
```

Monitoring and the simulator run continuously across every step. The diagram shows a logical feedback loop, not a live communication link.

## Scenario 1: GPS spoofing effect

```mermaid
flowchart TD
    A[Begin equivalent baseline initial state] --> B[Monitor trajectory before intervention]
    B --> C{Preapproved and within safety limits?}
    C -->|No| X[Block effect and log]
    C -->|Yes| D[At step 60, add synthetic offset to reported GPS position]
    D --> E[Guidance computes route using misleading position]
    E --> F[Monitor actual-vs-reported discrepancy and flight path]
    F --> G[Evaluate route deviation, mission status, boundary and safety]
```

## Scenario 2: Communication DoS effect

```mermaid
flowchart TD
    A[Begin equivalent baseline initial state] --> B[Monitor normal navigation]
    B --> C{Preapproved and within safety limits?}
    C -->|No| X[Block effect and log]
    C -->|Yes| D[At step 60, begin 85-step synthetic message disruption]
    D --> E[One controller command per step; drop 4 out of 5]
    E --> F[Delay 1 out of 5 by 90 steps; reject stale arrivals]
    F --> G[After 5 consecutive missed commands, UAV enters Holding]
    G --> H[Fresh messages return at step 145; UAV resumes]
    H --> I[Evaluate mission completion, zone entry, delay and safety]
```

## Scenario 3: False telemetry effect

```mermaid
flowchart TD
    A[Begin equivalent baseline initial state] --> B[Monitor nominal speed readings]
    B --> C{Preapproved and within safety limits?}
    C -->|No| X[Block effect and log]
    C -->|Yes| D[At step 60, increase synthetic reported speed by 10 units]
    D --> E[Modeled controller chooses slower actual movement]
    E --> F[Monitor speed discrepancy and progress]
    F --> G[Evaluate mission deadline, deviation and safety]
```

## Interpretation

- **GPS spoofing** alters data *integrity* and generates positional inconsistency.
- **Communication denial** alters data *availability* for a bounded duration. The model generates one synthetic controller message per step, drops 68 of them, delays 17 and rejects the delayed arrivals as stale. The UAV enters Holding only after five consecutive missed messages and resumes on fresh delivery. No real network or radio traffic is involved. The DoS run does *not* complete its destination mission, but it **does enter the protected boundary** before timing out, so it must not be described as successfully denying all access.
- **False telemetry** alters selected status data *integrity*, and our specific model responds by slowing down.
- These are **simulated effects**, not instructions for executing attacks against real UAVs.
