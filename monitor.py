"""
monitor.py - System Health Snapshot (SkillMe Week 1)

Prints a quick health report of your computer:
  * disk space (total / used / free)
  * total size of a folder
  * the 5 largest files in that folder
and appends a one-line summary to health_log.txt on every run.

Uses only the Python standard library (os, shutil, datetime).
Run with:  python monitor.py
"""

import os
import shutil
from datetime import datetime

LOG_FILE = "health_log.txt"
BYTES_PER_GB = 1024 ** 3


def human_size(num_bytes):
    """Turn a byte count into a readable string, e.g. 5242880 -> '5.0 MB'."""
    size = float(num_bytes)
    units = ["B", "KB", "MB", "GB", "TB", "PB"]
    for unit in units:
        if size < 1024 or unit == units[-1]:
            if unit == "B":
                return f"{int(size)} B"
            return f"{size:.1f} {unit}"
        size /= 1024


def disk_usage(path):
    """Return (total, used, free) space in GB for the drive that holds `path`."""
    usage = shutil.disk_usage(path)
    total_gb = round(usage.total / BYTES_PER_GB, 2)
    used_gb = round(usage.used / BYTES_PER_GB, 2)
    free_gb = round(usage.free / BYTES_PER_GB, 2)
    return total_gb, used_gb, free_gb


def folder_size(path):
    """Add up the size (in bytes) of every file inside `path`, including subfolders."""
    total = 0
    for root, dirs, files in os.walk(path):
        for name in files:
            try:
                total += os.path.getsize(os.path.join(root, name))
            except (PermissionError, FileNotFoundError, OSError):
                # Locked system files or files deleted mid-scan: skip them
                continue
    return total


def largest_files(path, n=5):
    """Return the `n` biggest files in `path` as a list of (size, filepath), largest first."""
    all_files = []
    for root, dirs, files in os.walk(path):
        for name in files:
            filepath = os.path.join(root, name)
            try:
                all_files.append((os.path.getsize(filepath), filepath))
            except (PermissionError, FileNotFoundError, OSError):
                continue
    all_files.sort(reverse=True)
    return all_files[:n]


def write_log(timestamp, free_percent, folder, folder_bytes):
    """Append exactly one summary line to health_log.txt (mode 'a' keeps old lines)."""
    log_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), LOG_FILE)
    line = (f"{timestamp} | free disk: {free_percent:.1f}% | "
            f"folder: {folder} | size: {human_size(folder_bytes)}\n")
    with open(log_path, "a", encoding="utf-8") as log:
        log.write(line)
    return log_path


def main():
    folder = input("Which folder should I scan? (press Enter for current folder): ").strip()
    folder = folder.strip('"').strip("'")  # handles paths pasted with quotes
    if not folder:
        folder = os.getcwd()
    folder = os.path.abspath(os.path.expanduser(folder))

    if not os.path.isdir(folder):
        print(f"\nSorry, the folder '{folder}' does not exist. "
              "Please check the path and try again.")
        return

    print("\nScanning... (big folders can take a little while)")
    now = datetime.now()
    timestamp = now.strftime("%Y-%m-%d %H:%M:%S")

    total_gb, used_gb, free_gb = disk_usage(folder)
    free_percent = (free_gb / total_gb) * 100 if total_gb else 0
    size_bytes = folder_size(folder)
    top_files = largest_files(folder, 5)

    gb = BYTES_PER_GB
    print("\n" + "=" * 55)
    print("            SYSTEM HEALTH SNAPSHOT")
    print(f"            {timestamp}")
    print("=" * 55)

    print("\n[ Disk Space ]")
    print(f"  Total : {human_size(total_gb * gb)}")
    print(f"  Used  : {human_size(used_gb * gb)}")
    print(f"  Free  : {human_size(free_gb * gb)}  ({free_percent:.1f}% free)")

    print("\n[ Folder Size ]")
    print(f"  {folder}")
    print(f"  Total : {human_size(size_bytes)}")

    print("\n[ Top 5 Largest Files ]")
    if top_files:
        for rank, (size, path) in enumerate(top_files, start=1):
            print(f"  {rank}. {human_size(size):>10}  {path}")
    else:
        print("  No files found in this folder.")

    log_path = write_log(timestamp, free_percent, folder, size_bytes)
    print("\n" + "=" * 55)
    print(f"Summary saved to {log_path}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nScan cancelled.")