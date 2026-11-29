# Changelog

## v1.1 - 30 November 2026

Updated the educational CPS simulator to match the latest VS Code work and the message-based communication DoS design.

- Replaced the simple DoS Boolean switch with one virtual controller command per step, using synthetic drops, delays, arrival and stale-message expiry. This creates no actual network packets or radio transmissions.
- Added the drone's five-consecutive-missed-command timeout before entering Holding; it resumes on a fresh command.
- Retained different outcomes for GPS spoofing (diversion), communication DoS (hold followed by late arrival) and false speed telemetry (unnecessary slowdown).
- Updated the GUI with messages sent, delivered, dropped, delayed, expired, link status, and missed-command count.
- Exported communication counters to CSV and added `results/communication_messages.png`.
- Re-ran fixed-size, deterministic trials: DoS reports 68 dropped, 17 delayed, 17 expired, 235 delivered messages from 320 generated; trajectory deviation 243.00 abstract units.
- Corrected the report to distinguish **failure to reach the exact destination** from **entry into the restricted zone**: the DoS run times out but enters the protected boundary. It cannot be described as completely preventing entry.
- Added automated tests for message accounting, holding after five missed commands, and the zone-entry caveat; **12 of 12 headless tests pass**.
- Rebuilt `docs/technical_report.pdf` and regenerated graphs and CSV results.

**Scope:** All scenarios remain software-only abstract models. Results are not operational counter-UAV efficacy claims. Pygame GUI interaction should be verified on the Windows demonstration computer.
