"""Basic protocol and read-only sandbox checks against disposable files."""
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import subprocess

SOURCE = Path(__file__).resolve().parents[1] / "mcp/tba_mcp.py"
SPEC = importlib.util.spec_from_file_location("tba_mcp", SOURCE)
MCP = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MCP)


def call(session, method, params=None, ident=1):
    request = {"jsonrpc": "2.0", "method": method, "params": params or {}}
    if ident is not None:
        request["id"] = ident
    return session.handle(json.dumps(request))


def initialized(fd=None):
    session = MCP.Session(fd)
    reply = call(session, "initialize", {
        "protocolVersion": MCP.PROTOCOL, "clientInfo": {"name": "fixture", "version": "1"},
        "capabilities": {},
    })
    assert reply["result"]["capabilities"] == {"tools": {}}
    call(session, "notifications/initialized", ident=None)
    return session


class McpStarterTests(unittest.TestCase):
    def test_requires_initialization_and_disallows_arbitrary_tools(self):
        self.assertIn("error", call(MCP.Session(None), "tools/list"))
        session = initialized()
        self.assertEqual(len(call(session, "tools/list")["result"]["tools"]), 1)
        self.assertIn("error", call(session, "tools/call", {"name": "system.shell", "arguments": {}}))
        self.assertIn("error", call(session, "tools/call", {"name": "tba.clock", "arguments": {"path": "/etc"}}))

    def test_sandboxed_checksum_and_symlink_refusal(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "fixture.txt"
            contents = b"temporary TBA fixture"
            path.write_bytes(contents)
            link = root / "symlink"
            link.symlink_to(path)
            with self.assertRaises(OSError):
                with MCP.task_file(link):
                    self.fail("Symlink was accepted")
            with MCP.task_file(path) as descriptor:
                session = initialized(descriptor)
                output = call(session, "tools/call", {"name": "tba.file_sha256", "arguments": {}})
            self.assertEqual(output["result"]["content"][0]["text"], hashlib.sha256(contents).hexdigest())
            self.assertEqual(path.read_bytes(), contents)

    def test_failed_sandbox_and_timeout_report_errors(self):
        session = initialized()
        for error in (subprocess.TimeoutExpired("sandbox", 5), OSError("sandbox unavailable")):
            with self.subTest(error=error), patch.object(MCP, "sandbox", side_effect=error):
                output = call(session, "tools/call", {"name": "tba.clock"})
                self.assertTrue(output["result"]["isError"])
