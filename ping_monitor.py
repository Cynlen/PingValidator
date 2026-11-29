import subprocess
import re
import time
from datetime import datetime

TARGET = "8.8.8.8"
INTERVAL = 1  # seconds


def ping(host):
    """Ping host once and return (latency_ms, ttl) or (None, None) on failure."""
    try:
        result = subprocess.run(
            ["ping", "-c", "1", "-W", "2", host],
            capture_output=True,
            text=True
        )
        output = result.stdout

        latency_match = re.search(r"time=([\d.]+)\s*ms", output)

        latency = float(latency_match.group(1)) if latency_match else None

        return latency
    except Exception as e:
        print(f"Error running ping: {e}")
        return None


def main():
    print(f"Starting ping monitor -> {TARGET} every {INTERVAL}s. Ctrl+C to stop.")
    while True:
        latency = ping(TARGET)
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        if latency is not None:
            print(f"[{timestamp}] latency={latency}ms")
        else:
            print(f"[{timestamp}] ping failed (host unreachable or timeout)")

        time.sleep(INTERVAL)


if __name__ == "__main__":
    main()
