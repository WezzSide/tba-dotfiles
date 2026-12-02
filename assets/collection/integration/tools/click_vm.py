#!/usr/bin/env python3
"""Move and click the USB tablet within a named test VM."""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("socket")
    parser.add_argument("x", type=int)
    parser.add_argument("y", type=int)
    parser.add_argument("width", type=int)
    parser.add_argument("height", type=int)
    args = parser.parse_args()
    if (not 0 <= args.x < args.width or not 0 <= args.y < args.height
            or min(args.width, args.height) < 2):
        parser.error("Point must be within the guest display")
    point = [{"type": "abs", "data": {"axis": axis, "value": round(32767 * value / (size - 1))}}
             for axis, value, size in [("x", args.x, args.width), ("y", args.y, args.height)]]
    monitor = Path(__file__).with_name("qmp.py")
    for events in (point + [{"type": "btn", "data": {"down": True, "button": "left"}}],
                   [{"type": "btn", "data": {"down": False, "button": "left"}}]):
        subprocess.run([sys.executable, monitor, args.socket, "input-send-event", json.dumps({"events": events})],
                       check=True)
        time.sleep(0.08)


if __name__ == "__main__":
    main()
