#!/usr/bin/env python3
"""Type a short, nonsecret command in the test VM through the QEMU keyboard."""
import argparse
import json
import socket
import string
import sys
import time

KEYS = {" ": "spc", "-": "minus", ".": "dot", "/": "slash", ";": "semicolon",
        "=": "equal", ":": "shift-semicolon", "_": "shift-minus",
        "|": "shift-backslash", ">": "shift-dot", "<": "shift-comma",
        "'": "apostrophe", '"': "shift-apostrophe", ",": "comma"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("socket")
    parser.add_argument("text", nargs="?")
    parser.add_argument("--no-enter", action="store_true")
    args = parser.parse_args()
    keys = []
    for char in args.text if args.text is not None else sys.stdin.read().strip():
        if char in string.ascii_lowercase + string.digits:
            keys.append(char)
        elif char in string.ascii_uppercase:
            keys.append("shift-" + char.lower())
        else:
            keys.append(KEYS[char])
    if not args.no_enter:
        keys.append("ret")
    with socket.socket(socket.AF_UNIX) as connection:
        connection.settimeout(10)
        connection.connect(args.socket)
        with connection.makefile("rwb") as monitor:
            json.loads(monitor.readline())

            def send(execute, arguments):
                monitor.write(json.dumps({"execute": execute, "arguments": arguments}).encode() + b"\n")
                monitor.flush()
                for line in monitor:
                    response = json.loads(line)
                    if "error" in response:
                        raise ValueError(response["error"]["desc"])
                    if "return" in response:
                        if response["return"]:
                            raise ValueError(response["return"])
                        break

            send("qmp_capabilities", {})
            for key in keys:
                send("human-monitor-command", {"command-line": f"sendkey {key} 70"})
                time.sleep(0.12)


if __name__ == "__main__":
    main()
