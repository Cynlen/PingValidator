# PingValidator

A lightweight network latency monitor that pings one or more targets every second, writes the results to InfluxDB, and visualizes them in Grafana. Useful for diagnosing latency spikes, bufferbloat, and identifying which devices or apps are impacting your network.

## What it does

- Pings a list of targets (e.g. `8.8.8.8` and your router) every second
- Writes latency data to InfluxDB with each target tagged by host
- Grafana overlays all targets on a single graph so you can compare them
- Runs automatically on boot via cron

## Requirements

- Linux (tested on Ubuntu 24.04)
- Python 3
- Docker + Docker Compose
- `influxdb-client` and `python-dotenv` Python packages

## Setup

### 1. Clone the repo

```bash
git clone git@github.com:Cynlen/PingValidator.git
cd PingValidator
```

### 2. Install Python dependencies

```bash
pip3 install influxdb-client python-dotenv --break-system-packages
```

### 3. Configure your environment

Copy the example below into a `.env` file in the project root. This file is gitignored and will never be committed.

```
INFLUXDB_USERNAME=admin
INFLUXDB_PASSWORD=yourpassword
INFLUXDB_TOKEN=your-secret-token
INFLUXDB_ORG=YourOrgName
INFLUXDB_BUCKET=ping_metrics
```

Choose any values you want — just make sure they're consistent across the `.env`, Docker, and Grafana.

### 4. Start InfluxDB and Grafana

```bash
sudo docker compose up -d
```

This starts:
- **InfluxDB** at `http://localhost:8086`
- **Grafana** at `http://localhost:3000` (default login: `admin` / `admin`)

### 5. Configure your targets

Open `ping_monitor.py` and update the `TARGETS` list with the hosts you want to monitor:

```python
TARGETS = ["8.8.8.8", "192.168.1.1"]  # add or remove targets as needed
```

To find your router's IP on Linux:

```bash
ip route | grep default
```

### 6. Run the script

```bash
python3 ping_monitor.py
```

Or run it in the background:

```bash
nohup python3 /path/to/ping_monitor.py >> ~/ping_monitor.log 2>&1 &
```

### 7. Auto-start on boot

Add this to your crontab (`crontab -e`):

```
@reboot sleep 30 && /usr/bin/python3 /path/to/PingValidator/ping_monitor.py >> ~/ping_monitor.log 2>&1
```

The 30 second delay ensures the network is up before the script starts.

## Grafana setup

1. Go to `http://localhost:3000` and log in
2. Go to **Connections → Data sources → Add data source** and select **InfluxDB**
3. Set **Query Language** to `Flux`
4. Set **URL** to `http://influxdb:8086` (use the container name, not localhost)
5. Set **Organization**, **Token**, and **Default Bucket** to match your `.env`
6. Click **Save & Test**
7. Create a new dashboard, add a panel, and use this query:

```flux
from(bucket: "ping_metrics")
  |> range(start: -1h)
  |> filter(fn: (r) => r._measurement == "ping")
  |> filter(fn: (r) => r._field == "latency_ms")
```

This will plot all targets as separate lines on the same graph.

## Data persistence

Both InfluxDB and Grafana use named Docker volumes (`influxdb-data` and `grafana-data`), so your data and dashboard configuration survive reboots and container restarts. Avoid `docker compose down -v` as that will wipe the volumes.

## Checking status

```bash
# confirm containers are running
sudo docker ps

# confirm the monitor script is running
ps aux | grep ping_monitor.py | grep -v grep

# tail the log
tail -f ~/ping_monitor.log
```
