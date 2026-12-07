"""Instructor only. Runs the writing-voice checker on each exported file and prints only the hard-rule sections."""
import subprocess, sys
from pathlib import Path
CHECK = Path.home() / ".claude/skills/writing-voice/check_style.py"
KEEP = ("1. EM", "2. SEMI", "3. COLONS", "6. FORBIDDEN", "12. OXFORD")
for f in sys.argv[1:]:
    out = subprocess.run([sys.executable, str(CHECK), f], capture_output=True, text=True, encoding="utf-8").stdout
    print("===", f)
    keep = False
    for line in out.splitlines():
        if line[:3].strip().rstrip(".").isdigit() or line.startswith(("1", "2", "3", "4", "5", "6", "7", "8", "9")):
            keep = line.startswith(KEEP)
        if keep or "Yet" in line:
            print(line)
