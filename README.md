# Block-YouTube-Until-Noon

# Block YouTube Until Noon (for Windows / macOS / Linux)

## Overview
This script is a simple utility that rewrites the OS hosts file to block access to YouTube from 00:00 to 12:00 (local time).  
At noon, it automatically restores access.

- Works on Windows / macOS / Linux
- Requires Administrator (Windows) or root (macOS/Linux) privileges
- No external communication, only standard Python libraries
- Automatically creates a `.bak` backup of the hosts file

---

## Specification
- Block time: **00:00 to 12:00 (local time)**  
- Target domains:  
  - `youtube.com`  
  - `www.youtube.com`  
  - `m.youtube.com`  
  - `youtu.be`  
  - `i.ytimg.com`  
  - etc.  

---

## Installation and Usage

### Windows
1. Install Python 3.x (`py -V` or `python -V` to check).  
2. Open Command Prompt as Administrator.  
3. Save the script and run it:  
   ```bat
   py "C:\path\to\block_youtube_until_noon.py"
macOS / Linux
bash
sudo python3 block_youtube_until_noon.py
Automatic Execution (Windows Task Scheduler)
Set up a new task in Task Scheduler  "Create Task"

General:
Check "Run with highest privileges"

Triggers:
"Daily at 00:00"

(Optional) On wake from sleep: Event log:"System", Source:"Power-Troubleshooter", Event ID:1

Actions:

Program: py (or the full path to python.exe)

Arguments: "C:\path\to\block_youtube_until_noon.py"

Settings:
"If the scheduled start is missed, run as soon as possible"
"If the task is already running, do not start a new instance"

Caution
Use at your own risk.
Editing the hosts file requires Administrator/root privileges.
Some corporate environments or security software may block this modification.
If you force-quit the script or shut down before noon, the block may remain.
Solution: Re-run the script (which also handles unblocking).
On IPv6 networks, adding a loopback entry (::1) is recommended.

License
MIT License
You are free to modify and redistribute this program, but you are responsible for any consequences.