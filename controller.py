import socket
import threading
import json
import time
# test sync

CTRL_HOST = "127.0.0.1"
CTRL_PORT = 5000      # controller listens for SET commands here
MONITOR_HOST = "127.0.0.1"
MONITOR_PORT = 5001   # controller sends status to monitor here

TICK = 1.0  # seconds per simulation tick (short for demo)


class TrafficController:
    def __init__(self):
        # Default timing (like "normal operation")
        self.phase_green = {1: 3, 2: 3}  # seconds of green per phase
        self.current_phase = 1
        self.time_in_state = 0
        self.state = "GREEN"  # GREEN, YELLOW, RED
        self.running = True
        self.lock = threading.Lock()

        # UDP socket for commands
        self.cmd_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.cmd_sock.bind((CTRL_HOST, CTRL_PORT))
        self.cmd_sock.settimeout(0.1)

        # UDP socket for sending status
        self.status_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    def listen_for_commands(self):
        print(f"[Controller] Listening for commands on {CTRL_HOST}:{CTRL_PORT}")
        while self.running:
            try:
                data, addr = self.cmd_sock.recvfrom(4096)
            except socket.timeout:
                continue
            try:
                msg = json.loads(data.decode())
            except json.JSONDecodeError:
                print("[Controller] Received malformed command")
                continue

            if msg.get("cmd") == "SET_GREEN":
                phase = int(msg["phase"])
                new_green = int(msg["green"])
                with self.lock:
                    self.phase_green[phase] = new_green
                print(f"[Controller] Updated phase {phase} GREEN to {new_green}s (from {addr})")

            elif msg.get("cmd") == "FORCE_STATE":
                # Danger: allows conflicting greens if abused
                with self.lock:
                    self.current_phase = int(msg["phase"])
                    self.state = msg.get("state", "GREEN")
                    self.time_in_state = 0
                print(f"[Controller] Forced phase {self.current_phase} to {self.state} (from {addr})")

            elif msg.get("cmd") == "SHUTDOWN":
                print("[Controller] Shutdown command received")
                self.running = False

    def send_status(self):
        with self.lock:
            payload = {
                "phase": self.current_phase,
                "state": self.state,
                "time_in_state": self.time_in_state,
                "configured_green": self.phase_green[self.current_phase],
                "timestamp": time.time(),
            }
        self.status_sock.sendto(
            json.dumps(payload).encode(),
            (MONITOR_HOST, MONITOR_PORT),
        )

    def run(self):
        listener = threading.Thread(target=self.listen_for_commands, daemon=True)
        listener.start()

        print("[Controller] Starting main loop (Ctrl+C to stop)")
        while self.running:
            time.sleep(TICK)
            with self.lock:
                self.time_in_state += TICK
                # Very simple 2-phase controller for demo
                green_limit = self.phase_green[self.current_phase]

                if self.state == "GREEN" and self.time_in_state >= green_limit:
                    self.state = "YELLOW"
                    self.time_in_state = 0
                elif self.state == "YELLOW" and self.time_in_state >= 1:
                    self.state = "RED"
                    self.time_in_state = 0
                elif self.state == "RED" and self.time_in_state >= 1:
                    # Switch to other phase
                    self.current_phase = 2 if self.current_phase == 1 else 1
                    self.state = "GREEN"
                    self.time_in_state = 0

            self.send_status()


if __name__ == "__main__":
    ctrl = TrafficController()
    try:
        ctrl.run()
    except KeyboardInterrupt:
        print("\n[Controller] Stopped by user")
