#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Block YouTube until local noon by editing the OS hosts file.
- Works on Windows, macOS, Linux.
- Requires administrator/root privileges to edit the hosts file.
- Run this script at login (e.g., Task Scheduler on Windows) to enforce every morning.
"""
import os
import sys
import time
from datetime import datetime, time as dtime
from pathlib import Path

BLOCK_START = dtime(0, 0, 0)    # 00:00
BLOCK_END   = dtime(12, 0, 0)   # 12:00 (noon, local time)
CHECK_INTERVAL_SEC = 120        # how often to re-check while running

HOSTS_PATHS = {
    "nt": r"C:\Windows\System32\drivers\etc\hosts",  # Windows
    "posix_macos": "/etc/hosts",                     # macOS
    "posix_linux": "/etc/hosts",                     # Linux
}

BLOCK_MARKER_START = "# BEGIN YOUTUBE BLOCK"
BLOCK_MARKER_END   = "# END YOUTUBE BLOCK"

YOUTUBE_DOMAINS = [
    "youtube.com",
    "www.youtube.com",
    "m.youtube.com",
    "youtu.be",
    "i.ytimg.com",
    "s.ytimg.com",
    "yt3.ggpht.com",
    "ytimg.l.google.com"
]

def get_hosts_path() -> Path:
    if os.name == "nt":
        return Path(HOSTS_PATHS["nt"])
    else:
        # Detect macOS vs Linux by platform
        import platform
        system = platform.system().lower()
        if "darwin" in system:
            return Path(HOSTS_PATHS["posix_macos"])
        else:
            return Path(HOSTS_PATHS["posix_linux"])

def have_admin_rights() -> bool:
    if os.name == "nt":
        try:
            import ctypes
            return ctypes.windll.shell32.IsUserAnAdmin() != 0
        except Exception:
            return False
    else:
        return os.geteuid() == 0

def make_block_snippet() -> str:
    lines = [BLOCK_MARKER_START]
    for d in YOUTUBE_DOMAINS:
        # redirect to loopback
        lines.append(f"127.0.0.1 {d}")
        lines.append(f"0.0.0.0 {d}")
    lines.append(BLOCK_MARKER_END)
    return "\n".join(lines) + "\n"

def remove_existing_block(text: str) -> str:
    start = text.find(BLOCK_MARKER_START)
    if start == -1:
        return text
    end = text.find(BLOCK_MARKER_END, start)
    if end == -1:
        # malformed block: remove from start marker to end of file
        return text[:start]
    # Remove inclusive of end marker line
    end_line_end = text.find("\n", end)
    if end_line_end == -1:
        end_line_end = len(text)
    else:
        end_line_end += 1
    return text[:start] + text[end_line_end:]

def update_hosts(block: bool) -> None:
    hosts_path = get_hosts_path()
    try:
        original = hosts_path.read_text(encoding="utf-8", errors="ignore")
    except Exception as e:
        print(f"[!] Failed to read hosts file: {hosts_path} ({e})")
        return

    # remove any prior block
    cleaned = remove_existing_block(original)

    if block:
        new_text = cleaned.rstrip() + "\n\n" + make_block_snippet()
    else:
        new_text = cleaned  # just ensure it's removed

    if new_text != original:
        try:
            # backup
            backup_path = hosts_path.with_suffix(".bak")
            backup_path.write_text(original, encoding="utf-8", errors="ignore")
            hosts_path.write_text(new_text, encoding="utf-8")
            print(f"[+] Hosts updated. Block={'ON' if block else 'OFF'}")
        except Exception as e:
            print(f"[!] Failed to write hosts file: {hosts_path} ({e})")
    else:
        print(f"[-] No change needed. Block={'ON' if block else 'OFF'}")

def in_block_window(now: datetime) -> bool:
    t = now.time()
    # Handle simple 00:00 -> 12:00 window
    return BLOCK_START <= t < BLOCK_END

def main():
    if not have_admin_rights():
        print("[!] This script needs administrator/root privileges to edit the hosts file.")
        if os.name == "nt":
            print("    Right-click Python and 'Run as administrator', or set the Task to 'Run with highest privileges'.")
        else:
            print("    Re-run with sudo:  sudo python3 block_youtube_until_noon.py")
        # Continue anyway to show state but we can't apply changes
    hosts_path = get_hosts_path()
    print(f"[*] Using hosts file: {hosts_path}")
    print(f"[*] Blocking window: {BLOCK_START.strftime('%H:%M')} - {BLOCK_END.strftime('%H:%M')} (local time)")
    last_state = None

    while True:
        now = datetime.now()
        should_block = in_block_window(now)
        if should_block != last_state:
            update_hosts(should_block)
            last_state = should_block
        # After noon, we can exit if you don't want a long-running process
        if not should_block:
            # Ensure block is OFF then exit
            time.sleep(1)
            # One last ensure-off (no-op if already clean)
            update_hosts(False)
            print("[*] Past noon. Exiting.")
            break
        time.sleep(CHECK_INTERVAL_SEC)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n[!] Interrupted by user. Restoring unblock state...")
        try:
            update_hosts(False)
        except Exception:
            pass
        sys.exit(0)
