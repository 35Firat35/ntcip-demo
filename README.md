Components
1. controller.py

Simulates an NTCIP traffic controller.

Listens for unauthenticated UDP commands

Processes:

SET_GREEN → sets green duration for a phase

FORCE_STATE → forces a phase to GREEN

Sends periodic status to monitor

Demonstrates weak NTCIP security model (no authentication)

2. monitor.py

Real-time anomaly detection module.

Implements safety invariants:

Maximum allowed green duration

Forbidden phase conflicts

Detects:

Infinite green attacks

Conflicting GREEN signals

Functions as a lightweight IDS

3. attacker.py

Simulated attacker module that sends malicious payloads:

Infinite GREEN (999 seconds)

Forces phase 2 to GREEN while phase 1 is GREEN

Exploits unauthenticated SET commands (legacy NTCIP weakness)

🚦 Attack Scenario (Summary)

Attacker injects malicious SET and FORCE_STATE commands

Controller accepts the commands without authentication

Monitor detects anomalies including:

Green duration exceeding thresholds

Conflicting signals between phases

This demonstrates real-world safety risks and
cross-modal cascading failures in transportation systems.

▶️ How to Run

Open three terminals:

Terminal 1 — Controller
python controller.py

Terminal 2 — Monitor
python monitor.py

Terminal 3 — Attacker
python attacker.py

📝 Purpose

This project demonstrates:

Weaknesses in legacy NTCIP communication

Real-world risks (conflicting greens → crash scenario)

Importance of authentication, message integrity, and system hardening

Systems-thinking principles from CYSE 465

📦 Files
File	Description
controller.py	Traffic controller simulation
monitor.py	Security and anomaly detection
attacker.py	Malicious payload generator
✔ Status

Ready for academic review and presentation.
Includes full attack + detection simulation.
