# System Monitor

A lightweight, real-time terminal-based system monitor built with Python. Displays live CPU, RAM, Disk, Network, and process stats with color-coded output. No GUI needed — runs entirely in your terminal.

---

## Features

- Real-time CPU usage with color-coded bars (green/yellow/red thresholds)
- RAM and Swap memory tracking
- Disk usage for all mounted partitions
- Network I/O stats (bytes + packets sent/received)
- Top N processes sorted by memory consumption
- Configurable refresh interval
- Cross-platform (Windows, Linux, macOS)
- Minimal dependencies

---

## Requirements

- Python 3.8 or higher
- psutil
- colorama

---

## Installation

```bash
git clone https://github.com/yourusername/system-monitor.git
cd system-monitor
pip install -r requirements.txt
```

---

## Usage

```bash
python main.py
```

On launch, you will be prompted for two settings:

```
[?] Refresh interval in seconds (Default: 2.0):
[?] Top processes to show (Default: 10):
```

Press Enter to use defaults, or type a custom value.

Press `Ctrl+C` at any time to stop the monitor.

---

## Output Format

Each line follows this format:

```
HH:MM:SS  TAG  message
```

Tags:

| Tag | Color   | Meaning              |
|-----|---------|----------------------|
| SYS | Purple  | System information   |
| INF | Blue    | Metrics / stats      |
| COP | Green   | Process entries      |
| WAR | Yellow  | Warnings             |
| DBG | Red     | Errors               |

---

## Example Output

```
12:04:31  SYS  OS | Windows 10.0.26100
12:04:31  SYS  Host | DESKTOP-ABC123
12:04:31  SYS  Arch | AMD64
12:04:31  SYS  Uptime | 4h 12m 33s
12:04:31  SYS  Python | 3.12.10

12:04:31  INF  CPU | ||||||||............ 42.3% | 3400MHz | 8P/16L cores
12:04:31  INF  RAM | ||||||||||||||...... 68.2% | 10.9GB / 16.0GB
12:04:31  INF  Swap | ||.................. 8.4% | 1.3GB / 16.0GB

12:04:31  INF  Disk C:\    | |||||||||||.... 74.2% | 380.1GB / 512.0GB
12:04:31  INF  Disk D:\    | |||............ 18.6% | 186.2GB / 1.0TB

12:04:31  INF  Net Sent | 1.2GB (842,103 pkts)
12:04:31  INF  Net Recv | 4.8GB (3,201,445 pkts)

12:04:31  SYS  Top Processes (by memory)
12:04:31  COP  chrome.exe           | MEM   4.2% | CPU   1.8%
12:04:31  COP  code.exe             | MEM   2.1% | CPU   0.4%
12:04:31  COP  python.exe           | MEM   1.8% | CPU  12.3%
```

---

## How It Works

1. `psutil` collects system metrics (CPU, memory, disk, network, processes)
2. Each metric is formatted into a single log line with a colored tag
3. The screen clears and redraws every N seconds (configurable)
4. Color thresholds:
   - Green: below 50% usage
   - Yellow: 50-80% usage
   - Red: above 80% usage
5. Process list is sorted by memory percentage, descending

---

## Configuration

All configuration is done via the interactive prompts at startup:

| Setting           | Default | Description                          |
|-------------------|---------|--------------------------------------|
| Refresh interval  | 2.0s    | How often the display updates        |
| Process count     | 10      | Number of top processes to display   |

To change defaults permanently, edit the constants at the top of `main.py`:

```python
REFRESH_INTERVAL = 2.0
PROCESS_COUNT = 10
```

---

## File Structure

```
system-monitor/
  main.py            - Main script
  requirements.txt   - Python dependencies
  README.md          - This file
```

---

## License

MIT
