import socket
import json
import time

MONITOR_HOST = "127.0.0.1"
MONITOR_PORT = 5001

# Security invariants
MAX_GREEN_SECONDS = 10  # anything higher is suspicious
CONFLICTING_PHASES = {1: 2, 2: 1}

# track current state by phase to detect conflicts
phase_states = {1: "RED", 2: "RED"}


def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((MONITOR_HOST, MONITOR_PORT))
    print(f"[Monitor] Listening for status on {MONITOR_HOST}:{MONITOR_PORT}")
    while True:
        data, addr = sock.recvfrom(4096)
        try:
            msg = json.loads(data.decode())
        except json.JSONDecodeError:
            print("[Monitor] Received malformed status")
            continue

        phase = int(msg["phase"])
        state = msg["state"]
        time_in_state = float(msg["time_in_state"])
        configured_green = float(msg["configured_green"])

        phase_states[phase] = state

        print(
            f"[Monitor] Phase {phase} = {state:<6} | "
            f"time_in_state={time_in_state:.1f}s | "
            f"configured_green={configured_green:.1f}s"
        )

        alerts = []

        # Invariant 1: Green time too large (e.g., infinite green)
        if configured_green > MAX_GREEN_SECONDS:
            alerts.append(
                f"GREEN time {configured_green:.1f}s exceeds "
                f"limit {MAX_GREEN_SECONDS}s (possible spoofed SET command)"
            )

        # Invariant 2: Conflicting greens
        other = CONFLICTING_PHASES[phase]
        if state == "GREEN" and phase_states.get(other) == "GREEN":
            alerts.append(
                f"Conflict: phases {phase} and {other} both GREEN "
                "(possible malicious FORCE_STATE command)"
            )

        # Print alerts
        for alert in alerts:
            print("  [ALERT]", alert)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n[Monitor] Stopped by user")
