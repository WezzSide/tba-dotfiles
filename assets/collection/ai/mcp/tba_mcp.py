#!/usr/bin/env python3
"""Experimental local MCP starter. Clock and an explicitly selected read-only file."""
import argparse
import asyncio
from contextlib import contextmanager
import json
import os
from pathlib import Path
import socket
import stat
import struct
import subprocess
import sys

PROTOCOL = "2025-06-18"
MAX_MESSAGE = 4096
TIMEOUT = 5
TASK_MAX = 64 * 1024**2
TOOLS = [
    {"name": "tba.clock", "description": "Return the current UTC time.",
     "inputSchema": {"type": "object", "additionalProperties": False}},
    {"name": "tba.file_sha256", "description": "Hash the one file selected when starting the broker.",
     "inputSchema": {"type": "object", "additionalProperties": False}},
]
CLOCK = "from datetime import datetime, timezone; print(datetime.now(timezone.utc).isoformat())"
FILE_HASH = '''
import hashlib
with open("/task-file", "rb") as stream:
    result = hashlib.sha256()
    remaining = 64 * 1024**2
    while chunk := stream.read(1024 * 1024):
        remaining -= len(chunk)
        if remaining < 0:
            raise SystemExit("File grew beyond the task limit")
        result.update(chunk)
    print(result.hexdigest())
'''


@contextmanager
def task_file(path):
    if path is None:
        yield None
        return
    path = path.absolute()
    if ".." in path.parts or len(path.parts) < 2:
        raise ValueError("Select one regular file using a direct path")
    parent = os.open("/", os.O_RDONLY | os.O_DIRECTORY)
    try:
        for name in path.parts[1:-1]:
            next_fd = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
            os.close(parent)
            parent = next_fd
        fd = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
        try:
            info = os.fstat(fd)
            if not stat.S_ISREG(info.st_mode) or info.st_size > TASK_MAX:
                raise ValueError("Select one regular file of at most 64 MiB")
            yield fd
        finally:
            os.close(fd)
    finally:
        os.close(parent)


def sandbox(script, fd=None):
    command = [
        "/usr/bin/bwrap", "--unshare-all", "--die-with-parent", "--new-session",
        "--clearenv", "--ro-bind", "/usr", "/usr", "--symlink", "usr/bin", "/bin",
        "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64",
        "--proc", "/proc", "--dev", "/dev",
    ]
    passed = ()
    if fd is not None:
        command += ["--ro-bind", f"/proc/self/fd/{fd}", "/task-file"]
        passed = (fd,)
    return subprocess.run([*command, "--", "/usr/bin/python3", "-I", "-S", "-c", script],
                          pass_fds=passed, timeout=TIMEOUT, check=True, text=True,
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout.strip()


class Session:
    def __init__(self, fd):
        self.fd = fd
        self.phase = "initialize"

    def handle(self, raw):
        ident = None
        try:
            request = json.loads(raw)
            if not isinstance(request, dict) or request.get("jsonrpc") != "2.0":
                raise ValueError("Invalid JSON-RPC request")
            method = request.get("method")
            ident = request.get("id")
            params = request.get("params", {})
            if not isinstance(params, dict):
                raise ValueError("Parameters must be an object")
            if ident is None:
                if method == "notifications/initialized" and self.phase == "initialized":
                    self.phase = "ready"
                return None
            if method == "initialize" and self.phase == "initialize":
                if params.get("protocolVersion") != PROTOCOL or not isinstance(params.get("clientInfo"), dict) or not isinstance(params.get("capabilities"), dict):
                    raise ValueError(f"Supported MCP protocol is {PROTOCOL}")
                self.phase = "initialized"
                result = {"protocolVersion": PROTOCOL, "capabilities": {"tools": {}},
                          "serverInfo": {"name": "tba-mcp-starter", "version": "0.1.0"}}
            elif method == "ping":
                result = {}
            elif self.phase != "ready":
                raise ValueError("Complete MCP initialization first")
            elif method == "tools/list":
                result = {"tools": TOOLS if self.fd is not None else TOOLS[:1]}
            elif method == "tools/call":
                result = self.call(params)
            else:
                return {"jsonrpc": "2.0", "id": ident, "error": {"code": -32601, "message": "Method unavailable"}}
            return {"jsonrpc": "2.0", "id": ident, "result": result}
        except (ValueError, TypeError) as error:
            return {"jsonrpc": "2.0", "id": ident, "error": {"code": -32602, "message": str(error)}}

    def call(self, params):
        args = params.get("arguments", {})
        if not isinstance(args, dict) or args:
            raise ValueError("This starter accepts no tool arguments")
        name = params.get("name")
        if name not in {"tba.clock", "tba.file_sha256"}:
            raise ValueError("Tool not allowed")
        if name == "tba.file_sha256" and self.fd is None:
            return self.result("No file selected for this session", error=True)
        try:
            if name == "tba.clock":
                return self.result(sandbox(CLOCK))
            return self.result(sandbox(FILE_HASH, self.fd))
        except subprocess.TimeoutExpired:
            return self.result("Sandbox task timed out", error=True)
        except (subprocess.CalledProcessError, OSError):
            return self.result("Sandbox task failed", error=True)

    @staticmethod
    def result(text, error=False):
        return {"content": [{"type": "text", "text": text}], "isError": error}


async def handle_client(reader, writer, fd):
    session = Session(fd)
    try:
        peer = writer.get_extra_info("socket").getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, struct.calcsize("3i"))
        _, uid, _ = struct.unpack("3i", peer)
        if uid != os.getuid():
            return
        for _ in range(24):
            line = await asyncio.wait_for(reader.readline(), TIMEOUT)
            if not line:
                return
            response = await asyncio.to_thread(session.handle, line)
            if response is not None:
                writer.write(json.dumps(response).encode("utf-8") + b"\n")
                await asyncio.wait_for(writer.drain(), TIMEOUT)
    except (OSError, ValueError, asyncio.TimeoutError):
        return
    finally:
        writer.close()


async def serve(fd):
    runtime = Path(os.environ["XDG_RUNTIME_DIR"])
    folder = runtime / "tba-mcp"
    folder.mkdir(mode=0o700, exist_ok=True)
    info = folder.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) != 0o700:
        raise ValueError("Expected a private per-user runtime directory")
    location = folder / "broker.sock"
    if os.path.lexists(location):
        raise ValueError("A broker socket already exists")
    previous_umask = os.umask(0o177)
    try:
        server = await asyncio.start_unix_server(lambda r, w: handle_client(r, w, fd), path=location, limit=MAX_MESSAGE)
    finally:
        os.umask(previous_umask)
    try:
        async with server:
            await server.serve_forever()
    finally:
        location.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--stdio", action="store_true", help="MCP newline-delimited JSON-RPC transport")
    mode.add_argument("--socket", action="store_true", help="Local user-owned Unix transport")
    parser.add_argument("--file", type=Path, help="One task file for the optional SHA-256 tool")
    args = parser.parse_args()
    with task_file(args.file) as fd:
        if args.socket:
            asyncio.run(serve(fd))
        else:
            session = Session(fd)
            while line := sys.stdin.buffer.readline(MAX_MESSAGE + 1):
                if len(line) > MAX_MESSAGE or not line.endswith(b"\n"):
                    raise SystemExit("MCP message exceeds the input limit")
                response = session.handle(line)
                if response is not None:
                    print(json.dumps(response), flush=True)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
