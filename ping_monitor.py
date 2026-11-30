import subprocess
import re
import time
from datetime import datetime
from dotenv import load_dotenv
import os
from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS

load_dotenv()

TARGETS = ["8.8.8.8", "192.168.1.1"]
INTERVAL = 1  # seconds

INFLUXDB_URL    = "http://localhost:8086"
INFLUXDB_TOKEN  = os.getenv("INFLUXDB_TOKEN")
INFLUXDB_ORG    = os.getenv("INFLUXDB_ORG")
INFLUXDB_BUCKET = os.getenv("INFLUXDB_BUCKET")


def ping(host):
    """Ping host once and return latency in ms, or None on failure."""
    try:
        result = subprocess.run(
            ["ping", "-c", "1", "-W", "2", host],
            capture_output=True,
            text=True
        )
        latency_match = re.search(r"time=([\d.]+)\s*ms", result.stdout)
        return float(latency_match.group(1)) if latency_match else None
    except Exception as e:
        print(f"Error running ping: {e}")
        return None


def main():
    client = InfluxDBClient(url=INFLUXDB_URL, token=INFLUXDB_TOKEN, org=INFLUXDB_ORG)
    write_api = client.write_api(write_options=SYNCHRONOUS)

    print(f"Starting ping monitor -> {TARGETS} every {INTERVAL}s. Ctrl+C to stop.")
    while True:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        for target in TARGETS:
            latency = ping(target)

            if latency is not None:
                print(f"[{timestamp}] {target} latency={latency}ms")

                point = (
                    Point("ping")
                    .tag("host", target)
                    .field("latency_ms", latency)
                )
                write_api.write(bucket=INFLUXDB_BUCKET, record=point)
            else:
                print(f"[{timestamp}] {target} ping failed (host unreachable or timeout)")

        time.sleep(INTERVAL)


if __name__ == "__main__":
    main()
