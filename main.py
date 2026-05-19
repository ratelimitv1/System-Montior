import time
import os
import sys
import platform
import threading
from datetime import datetime

try:
    import psutil
except ImportError:
    print("Install psutil: pip install psutil")
    sys.exit(1)

from colorama import Fore, Style, init
init()

# ─────────────────────────────────────────────────────────────────────────────
#  CONFIG
# ─────────────────────────────────────────────────────────────────────────────
REFRESH_INTERVAL = 2.0
PROCESS_COUNT = 10

# ─────────────────────────────────────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────────────────────────────────────
def get_timestamp() -> str:
    return datetime.now().strftime("%H:%M:%S")

def log(log_type: str, message: str):
    timestamp = get_timestamp()
    
    if log_type == "COP":
        tag = f"{Fore.GREEN}COP{Style.RESET_ALL}"
    elif log_type == "DBG":
        tag = f"{Fore.RED}DBG{Style.RESET_ALL}"
    elif log_type == "WAR":
        tag = f"{Fore.YELLOW}WAR{Style.RESET_ALL}"
    elif log_type == "INF":
        tag = f"{Fore.BLUE}INF{Style.RESET_ALL}"
    elif log_type == "SYS":
        tag = f"{Fore.MAGENTA}SYS{Style.RESET_ALL}"
    else:
        tag = f"{Fore.WHITE}{log_type}{Style.RESET_ALL}"
    
    print(f"{Fore.WHITE}{timestamp}{Style.RESET_ALL}  {tag}  {Fore.WHITE}{message}{Style.RESET_ALL}")

def get_size(bytes_val):
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if bytes_val < 1024:
            return f"{bytes_val:.1f}{unit}"
        bytes_val /= 1024
    return f"{bytes_val:.1f}PB"

def format_uptime(seconds):
    hours, remainder = divmod(int(seconds), 3600)
    minutes, secs = divmod(remainder, 60)
    if hours > 0:
        return f"{hours}h {minutes}m {secs}s"
    return f"{minutes}m {secs}s"

def bar(percent, width=20):
    filled = int(width * percent / 100)
    empty = width - filled
    return f"{'|' * filled}{'.' * empty}"

# ─────────────────────────────────────────────────────────────────────────────
#  DISPLAY
# ─────────────────────────────────────────────────────────────────────────────
def display_banner():
    os.system('cls' if os.name == 'nt' else 'clear')
    print("")

def display_system_info():
    uname = platform.uname()
    boot = psutil.boot_time()
    uptime = time.time() - boot
    
    log("SYS", f"OS | {uname.system} {uname.release}")
    log("SYS", f"Host | {uname.node}")
    log("SYS", f"Arch | {uname.machine}")
    log("SYS", f"Uptime | {format_uptime(uptime)}")
    log("SYS", f"Python | {platform.python_version()}")

def display_cpu():
    cpu_percent = psutil.cpu_percent(interval=0.5)
    freq = psutil.cpu_freq()
    cores_p = psutil.cpu_count(logical=False)
    cores_l = psutil.cpu_count(logical=True)
    
    freq_str = f"{freq.current:.0f}MHz" if freq else "N/A"
    
    if cpu_percent < 50:
        color = Fore.GREEN
    elif cpu_percent < 80:
        color = Fore.YELLOW
    else:
        color = Fore.RED
    
    log("INF", f"CPU | {color}{bar(cpu_percent)}{Style.RESET_ALL} {color}{cpu_percent:.1f}%{Style.RESET_ALL} | {freq_str} | {cores_p}P/{cores_l}L cores")

def display_memory():
    mem = psutil.virtual_memory()
    swap = psutil.swap_memory()
    
    if mem.percent < 50:
        color = Fore.GREEN
    elif mem.percent < 80:
        color = Fore.YELLOW
    else:
        color = Fore.RED
    
    log("INF", f"RAM | {color}{bar(mem.percent)}{Style.RESET_ALL} {color}{mem.percent:.1f}%{Style.RESET_ALL} | {get_size(mem.used)} / {get_size(mem.total)}")
    
    if swap.total > 0:
        log("INF", f"Swap | {bar(swap.percent)} {swap.percent:.1f}% | {get_size(swap.used)} / {get_size(swap.total)}")

def display_disk():
    for part in psutil.disk_partitions():
        try:
            usage = psutil.disk_usage(part.mountpoint)
        except PermissionError:
            continue
        
        if usage.percent < 50:
            color = Fore.GREEN
        elif usage.percent < 80:
            color = Fore.YELLOW
        else:
            color = Fore.RED
        
        log("INF", f"Disk {part.mountpoint[:6]} | {color}{bar(usage.percent, 15)}{Style.RESET_ALL} {color}{usage.percent:.1f}%{Style.RESET_ALL} | {get_size(usage.used)} / {get_size(usage.total)}")

def display_network():
    net = psutil.net_io_counters()
    log("INF", f"Net Sent | {get_size(net.bytes_sent)} ({net.packets_sent:,} pkts)")
    log("INF", f"Net Recv | {get_size(net.bytes_recv)} ({net.packets_recv:,} pkts)")

def display_top_processes(count):
    procs = []
    for proc in psutil.process_iter(["pid", "name", "memory_percent", "cpu_percent"]):
        try:
            info = proc.info
            if info["memory_percent"] and info["memory_percent"] > 0.1:
                procs.append(info)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    
    procs.sort(key=lambda x: x["memory_percent"] or 0, reverse=True)
    
    for p in procs[:count]:
        name = (p["name"] or "?")[:20]
        mem = p["memory_percent"] or 0
        cpu = p["cpu_percent"] or 0
        log("COP", f"{name:<20} | MEM {mem:5.1f}% | CPU {cpu:5.1f}%")

# ─────────────────────────────────────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────────────────────────────────────
def main():
    if os.name == "nt":
        os.system("")
    
    display_banner()
    
    try:
        refresh_input = input(f"{Fore.LIGHTBLACK_EX}[{Fore.WHITE}?{Fore.LIGHTBLACK_EX}]{Style.RESET_ALL} Refresh interval in seconds (Default: {REFRESH_INTERVAL}): ").strip()
        if refresh_input:
            interval = float(refresh_input)
        else:
            interval = REFRESH_INTERVAL
    except ValueError:
        interval = REFRESH_INTERVAL
    
    try:
        proc_input = input(f"{Fore.LIGHTBLACK_EX}[{Fore.WHITE}?{Fore.LIGHTBLACK_EX}]{Style.RESET_ALL} Top processes to show (Default: {PROCESS_COUNT}): ").strip()
        if proc_input:
            proc_count = int(proc_input)
        else:
            proc_count = PROCESS_COUNT
    except ValueError:
        proc_count = PROCESS_COUNT
    
    print("")
    log("INF", f"Starting monitor | refresh {interval}s | top {proc_count} procs")
    log("INF", "Press Ctrl+C to stop")
    print("")
    
    try:
        while True:
            display_banner()
            
            display_system_info()
            print("")
            display_cpu()
            display_memory()
            print("")
            display_disk()
            print("")
            display_network()
            print("")
            
            ts = get_timestamp()
            print(f"{Fore.WHITE}{ts}{Style.RESET_ALL}  {Fore.MAGENTA}SYS{Style.RESET_ALL}  {Fore.WHITE}Top Processes (by memory){Style.RESET_ALL}")
            display_top_processes(proc_count)
            
            print("")
            print(f"{Fore.LIGHTBLACK_EX}--- refreshing in {interval}s | Ctrl+C to exit ---{Style.RESET_ALL}")
            
            time.sleep(interval)
    
    except KeyboardInterrupt:
        print("")
        log("WAR", "Monitor stopped")


if __name__ == "__main__":
    main()
