#!/usr/bin/env python3
"""Send one command to an explicitly selected, local QEMU monitor."""
import argparse
import json
import socket


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("socket")
    parser.add_argument("execute")
    parser.add_argument("arguments", nargs="?", default="{}")
    args = parser.parse_args()
    with socket.socket(socket.AF_UNIX) as connection:
        connection.settimeout(10)
        connection.connect(args.socket)
        with connection.makefile("rwb") as stream:
            greeting = json.loads(stream.readline())
            if "QMP" not in greeting:
                raise SystemExit("Expected a QEMU monitor greeting.")
            for command in (
                {"execute": "qmp_capabilities"},
                {"execute": args.execute, "arguments": json.loads(args.arguments)},
            ):
                stream.write(json.dumps(command).encode() + b"\n")
                stream.flush()
                for line in stream:
                    response = json.loads(line)
                    if "error" in response:
                        raise SystemExit(response["error"]["desc"])
                    if "return" in response:
                        break
                else:
                    raise SystemExit("QEMU closed the monitor connection.")
    print(json.dumps(response["return"]))


if __name__ == "__main__":
    main()
