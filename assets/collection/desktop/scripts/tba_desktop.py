#!/usr/bin/env python3
"""THE BLACK AGENCY desktop installer. Python 3.10+, standard library only.

All managed files are user-local. A persistent transaction journal supports
recovery from exceptions and interrupted runs. No command invokes sudo.
"""
from __future__ import annotations

import argparse
import ast
import copy
from contextlib import contextmanager, nullcontext
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shlex
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import uuid

VERSION = "1.1.0"
PACKAGE_ROOT = Path(__file__).resolve().parents[1]
PAYLOAD_MANIFEST = "desktop-payload.json"
PAYLOAD_DIRS = frozenset({"icons", "sounds", "terminal", "themes", "wallpapers"})
PAYLOAD_FILES = frozenset({
    "README.md", "START-HERE.html", "docs/SHOWCASE.html", "profiles.json",
    "install.sh", "uninstall.sh", "scripts/tba_desktop.py",
})
PAYLOAD_LIMIT = 256 * 1024**2
CHUNK_SIZE = 1024 * 1024
USER_THEME = "user-theme@gnome-shell-extensions.gcampax.github.com"


class DesktopError(RuntimeError):
    pass


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


@contextmanager
def regular_reader(path: Path):
    no_symlinks(path)
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise DesktopError(f"Not a regular file: {path}")
        yield stream


def digest(path: Path) -> str:
    with regular_reader(path) as stream:
        h = hashlib.sha256()
        for block in iter(lambda: stream.read(CHUNK_SIZE), b""):
            h.update(block)
        return h.hexdigest()


def no_symlinks(path: Path) -> None:
    """Refuse symlinks even when dangling, in any existing path component."""
    path = path.absolute()
    for component in reversed([path, *path.parents]):
        if component.is_symlink():
            raise DesktopError(f"Refusing symbolic-link destination: {component}")


def atomic_write(path: Path, data: bytes | Path, mode: int = 0o600, expected: str | None = None) -> str:
    no_symlinks(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=".tba-write-", dir=path.parent)
    temporary = Path(name)
    try:
        with os.fdopen(fd, "wb") as stream:
            if isinstance(data, Path):
                h = hashlib.sha256()
                with regular_reader(data) as source:
                    for block in iter(lambda: source.read(CHUNK_SIZE), b""):
                        stream.write(block)
                        h.update(block)
                actual = h.hexdigest()
            else:
                stream.write(data)
                actual = sha(data)
            if expected is not None and actual != expected:
                raise DesktopError(f"File changed while being copied: {data}")
            stream.flush()
            os.fsync(stream.fileno())
        temporary.chmod(mode)
        os.replace(temporary, path)
        return actual
    finally:
        temporary.unlink(missing_ok=True)


def json_bytes(value: object) -> bytes:
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()


def variant_string(value: str) -> str:
    return "'" + value.replace("\\", "\\\\").replace("'", "\\'") + "'"


def variant_list(values: list[str]) -> str:
    return "[" + ", ".join(variant_string(x) for x in values) + "]"


def parse_list(value: str) -> list[str]:
    if value.startswith("@as "):
        value = value[4:]
    try:
        parsed = ast.literal_eval(value)
    except (ValueError, SyntaxError) as exc:
        raise DesktopError(f"Cannot parse existing string-array setting: {value}") from exc
    if not isinstance(parsed, list) or not all(isinstance(x, str) for x in parsed):
        raise DesktopError("Expected a string-array setting.")
    return parsed


def variants_equal(left: str, right: str) -> bool:
    """Compare the string/bool/string-array variants used by this installer."""
    def normalize(value: str):
        value = value.strip()
        if value.startswith("@as "):
            value = value[4:]
        if value in ("true", "false"):
            return ("bool", value)
        try:
            parsed = ast.literal_eval(value)
            if isinstance(parsed, (str, list)):
                return (type(parsed).__name__, parsed)
        except (ValueError, SyntaxError):
            pass
        return ("raw", value)
    return normalize(left) == normalize(right)


class Settings:
    def __init__(self) -> None:
        self.available = shutil.which("gsettings") is not None
        self._schemas: set[str] | None = None
        self._keys: dict[str, set[str]] = {}

    def command(self, *args: str) -> str:
        if not self.available:
            raise DesktopError("gsettings is not installed; use a Zorin GNOME desktop session.")
        try:
            result = subprocess.run(
                ["gsettings", *args], text=True, capture_output=True, timeout=20, check=False
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise DesktopError(f"gsettings could not run: {exc}") from exc
        if result.returncode:
            raise DesktopError(f"gsettings {' '.join(args[:3])}: {result.stderr.strip()}")
        # Some dconf write failures report only a warning while exiting zero.
        if "failed to commit changes" in result.stderr.lower():
            raise DesktopError(result.stderr.strip())
        return result.stdout.strip()

    def exists(self, schema: str, key: str) -> bool:
        base = schema.split(":", 1)[0]
        if not self.available:
            return False
        if self._schemas is None:
            self._schemas = set(self.command("list-schemas").splitlines())
            self._schemas.update(self.command("list-relocatable-schemas").splitlines())
        if base not in self._schemas:
            return False
        if schema not in self._keys:
            self._keys[schema] = set(self.command("list-keys", schema).splitlines())
        return key in self._keys[schema]

    def get(self, schema: str, key: str) -> str:
        return self.command("get", schema, key)

    def writable(self, schema: str, key: str) -> bool:
        return self.command("writable", schema, key) == "true"

    def set(self, schema: str, key: str, value: str) -> None:
        self.command("set", schema, key, value)
        if not variants_equal(self.get(schema, key), value):
            raise DesktopError(f"Setting did not persist: {schema} {key}")

    def shell_enabled(self) -> bool:
        if not shutil.which("gnome-extensions"):
            return False
        try:
            result = subprocess.run(
                ["gnome-extensions", "list", "--enabled"],
                text=True, capture_output=True, timeout=15, check=False,
            )
        except (OSError, subprocess.TimeoutExpired):
            return False
        return result.returncode == 0 and USER_THEME in result.stdout.splitlines()


class Paths:
    def __init__(self, data: Path | None = None, state: Path | None = None) -> None:
        home = Path.home()
        data_root = data or Path(os.environ.get("XDG_DATA_HOME", home / ".local/share"))
        state_root = state or Path(os.environ.get("XDG_STATE_HOME", home / ".local/state"))
        if not data_root.is_absolute() or not state_root.is_absolute():
            raise DesktopError("XDG_DATA_HOME and XDG_STATE_HOME must be absolute paths.")
        self.data = Path(os.path.abspath(data_root))
        self.state = Path(os.path.abspath(state_root)) / "tba-zorin"
        self.payload = self.data / "tba-zorin" / VERSION
        self.ledger = self.state / "state.json"
        self.journal = self.state / "transaction.json"
        self.backups = self.state / "backups"

    def allowed(self, path: Path) -> None:
        # Resolve only for containment after explicitly refusing every symlink.
        no_symlinks(path)
        if not path.resolve(strict=False).is_relative_to(self.data.resolve(strict=False)):
            raise DesktopError(f"Managed path lies outside the user data directory: {path}")

    def check(self) -> None:
        no_symlinks(self.data)
        no_symlinks(self.state)
        no_symlinks(self.ledger)
        no_symlinks(self.journal)


@contextmanager
def state_lock(paths: Paths):
    """Serialize actual mutations; read-only commands do not create a lock."""
    paths.check()
    paths.state.mkdir(parents=True, exist_ok=True)
    path = paths.state / "operation.lock"
    no_symlinks(path)
    fd = os.open(path, os.O_CREAT | os.O_WRONLY | os.O_NOFOLLOW, 0o600)
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise DesktopError("Another TBA operation is running. Wait for it to finish before retrying.") from exc
        yield
    finally:
        os.close(fd)


class Transaction:
    """Write-ahead log; each step records its previous and intended state."""
    def __init__(self, paths: Paths, settings: Settings) -> None:
        self.paths = paths
        self.settings = settings
        if paths.journal.exists():
            raise DesktopError("An interrupted transaction exists. Run: python3 scripts/tba_desktop.py recover")
        paths.state.mkdir(parents=True, exist_ok=True)
        self.directory = Path(tempfile.mkdtemp(prefix="transaction-", dir=paths.state))
        self.doc = {
            "format": 1, "directory": str(self.directory), "entries": [],
            "state_before": paths.ledger.read_text() if paths.ledger.exists() else None,
            "created_directories": [], "started_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        self.flush()

    def flush(self) -> None:
        atomic_write(self.paths.journal, json_bytes(self.doc))

    def ensure_parents(self, parent: Path) -> None:
        missing = []
        p = parent
        while not p.exists():
            missing.append(str(p))
            p = p.parent
        for path in reversed(missing):
            self.doc["created_directories"].append(path)
            self.flush()
            Path(path).mkdir(exist_ok=True)

    def file(self, destination: Path, data: bytes | Path | None, mode: int = 0o644, expected: str | None = None) -> None:
        self.paths.allowed(destination)
        if destination.exists() and not destination.is_file():
            raise DesktopError(f"Destination is not a regular file: {destination}")
        before = None
        if destination.exists():
            backup = self.directory / f"{len(self.doc['entries']):05d}.bin"
            before_mode = stat.S_IMODE(destination.stat().st_mode)
            before_hash = atomic_write(backup, destination)
            before = {"backup": str(backup), "sha256": before_hash, "mode": before_mode}
        after = None
        if data is not None:
            if expected is None:
                expected = digest(data) if isinstance(data, Path) else sha(data)
            after = {"sha256": expected, "mode": mode}
        self.doc["entries"].append({"kind": "file", "path": str(destination), "before": before, "after": after})
        self.flush()
        if data is None:
            destination.unlink(missing_ok=True)
        else:
            self.ensure_parents(destination.parent)
            atomic_write(destination, data, mode, expected)

    def setting(self, schema: str, key: str, value: str) -> None:
        before = self.settings.get(schema, key)
        if variants_equal(before, value):
            return
        self.doc["entries"].append({"kind": "setting", "schema": schema, "key": key, "before": before, "after": value})
        self.flush()
        self.settings.set(schema, key, value)

    def commit(self, state: dict) -> str | None:
        atomic_write(self.paths.ledger, json_bytes(state))
        self.paths.journal.unlink()
        try:
            shutil.rmtree(self.directory)
        except OSError:
            return f"Committed successfully; temporary transaction backups remain at {self.directory}."
        return None

    def rollback(self) -> list[str]:
        return recover_transaction(self.paths, self.settings)


def matches_file(path: Path, info: dict | None) -> bool:
    if info is None:
        return not path.exists() and not path.is_symlink()
    return (path.is_file() and not path.is_symlink()
            and digest(path) == info["sha256"]
            and stat.S_IMODE(path.stat().st_mode) == info["mode"])


def recover_transaction(paths: Paths, settings: Settings) -> list[str]:
    paths.check()
    if not paths.journal.exists():
        return []
    doc = json.loads(paths.journal.read_text())
    directory = Path(doc["directory"])
    no_symlinks(directory)
    if directory.parent != paths.state or not directory.name.startswith("transaction-"):
        raise DesktopError("Unsafe transaction backup directory.")
    conflicts = []
    for entry in reversed(doc["entries"]):
        try:
            if entry["kind"] == "setting":
                now = settings.get(entry["schema"], entry["key"])
                if variants_equal(now, entry["before"]):
                    continue
                if not variants_equal(now, entry["after"]):
                    conflicts.append(f"Setting changed after interruption: {entry['schema']} {entry['key']}")
                    continue
                settings.set(entry["schema"], entry["key"], entry["before"])
            else:
                path = Path(entry["path"])
                paths.allowed(path)
                if matches_file(path, entry["before"]):
                    continue
                if not matches_file(path, entry["after"]):
                    conflicts.append(f"File changed after interruption: {path}")
                    continue
                if entry["before"] is None:
                    path.unlink(missing_ok=True)
                else:
                    backup = Path(entry["before"]["backup"])
                    no_symlinks(backup)
                    if backup.parent != directory or digest(backup) != entry["before"]["sha256"]:
                        raise DesktopError(f"Invalid transaction backup: {backup}")
                    atomic_write(path, backup, entry["before"]["mode"], entry["before"]["sha256"])
        except (OSError, DesktopError) as exc:
            conflicts.append(str(exc))
    if conflicts:
        return conflicts
    if doc["state_before"] is None:
        paths.ledger.unlink(missing_ok=True)
    else:
        atomic_write(paths.ledger, doc["state_before"].encode())
    for name in reversed(doc.get("created_directories", [])):
        path = Path(name)
        paths.allowed(path)
        try:
            path.rmdir()
        except (FileNotFoundError, OSError):
            pass
    paths.journal.unlink()
    try:
        shutil.rmtree(directory)
    except OSError:
        # Recovery is committed; obsolete backup cleanup is not a rollback error.
        pass
    return []


class Engine:
    def __init__(self, root: Path = PACKAGE_ROOT, paths: Paths | None = None, settings: Settings | None = None) -> None:
        self.root = root.absolute()
        self.paths = paths or Paths()
        self.settings = settings or Settings()
        self.messages: list[str] = []

    def load_state(self) -> dict:
        self.paths.check()
        if self.paths.journal.exists():
            raise DesktopError("A transaction is running or was interrupted. If no TBA operation is running, use the recover command.")
        if self.paths.ledger.exists():
            state = json.loads(self.paths.ledger.read_text())
            if state.get("format") != 1 or state.get("data_directory") != str(self.paths.data):
                raise DesktopError("State format or user data directory does not match this installation.")
            return state
        return {"format": 1, "version": VERSION, "data_directory": str(self.paths.data), "files": {}, "settings": {}, "created_directories": []}

    def profiles(self) -> dict:
        path = self.source("profiles.json")
        if not path.is_file():
            raise DesktopError("profiles.json is missing; keep the extracted package together.")
        data = json.loads(path.read_text())
        if data.get("version") != VERSION:
            raise DesktopError("Package and installer versions do not match.")
        return data["profiles"]

    def source(self, relative: str) -> Path:
        path = self.root / relative
        no_symlinks(path)
        if not path.absolute().is_relative_to(self.root) or ".." in Path(relative).parts:
            raise DesktopError("Package path escapes the package directory.")
        return path

    def file_plan(self, profile: dict, sounds: bool = False) -> dict[Path, tuple[Path | bytes, int]]:
        plan: dict[Path, tuple[Path | bytes, int]] = {}
        manifest = self.source(PAYLOAD_MANIFEST)
        with regular_reader(manifest) as stream:
            content = stream.read(CHUNK_SIZE + 1)
        if len(content) > CHUNK_SIZE:
            raise DesktopError("Desktop payload manifest is too large.")
        files = json.loads(content)["files"]
        if not isinstance(files, list):
            raise DesktopError("Invalid desktop payload manifest.")

        copies: list[Path] = []
        for kind, field in (("themes", "theme"), ("icons", "icon_theme")):
            name = profile[field]
            if not isinstance(name, str) or Path(name).name != name or name in (".", ".."):
                raise DesktopError(f"Invalid {field} name.")
            copies.append(Path(kind) / name)
        if sounds:
            copies.append(Path("sounds/TBA"))

        seen = set()
        total = 0
        for name in [PAYLOAD_MANIFEST, *files]:
            if not isinstance(name, str) or not name:
                raise DesktopError("Invalid payload path.")
            relative = Path(name)
            if relative.is_absolute() or relative.as_posix() != name or name in seen or (
                any(part.startswith(".") and part != ".libadwaita" for part in relative.parts)
                or (name not in PAYLOAD_FILES and name != PAYLOAD_MANIFEST
                    and (len(relative.parts) < 2 or relative.parts[0] not in PAYLOAD_DIRS))
            ):
                raise DesktopError(f"Invalid payload path: {name}")
            seen.add(name)
            source = self.source(name)
            info = source.stat()
            if not stat.S_ISREG(info.st_mode):
                raise DesktopError(f"Not a regular payload file: {source}")
            mode = 0o755 if info.st_mode & 0o111 else 0o644
            plan[self.paths.payload / relative] = (source, mode)
            destinations = 1
            for folder in copies:
                if relative.is_relative_to(folder):
                    plan[self.paths.data / relative] = (source, 0o644)
                    destinations += 1
            total += info.st_size * destinations
            if total > PAYLOAD_LIMIT:
                raise DesktopError(f"Desktop payload exceeds {PAYLOAD_LIMIT // 1024**2} MiB.")

        required = {"profiles.json", profile["wallpaper"]}
        for folder in copies:
            marker = "gtk-3.0/gtk.css" if folder.parts[0] == "themes" else "index.theme"
            required.add((folder / marker).as_posix())
        if missing := required - seen:
            raise DesktopError("Desktop payload manifest is missing: " + ", ".join(sorted(missing)))

        gallery_relative = "START-HERE.html" if "START-HERE.html" in seen else "docs/SHOWCASE.html"
        gallery = self.paths.payload / gallery_relative
        if gallery_relative in seen:
            # Desktop Entry quoting, not shell quoting; no shell is invoked.
            quoted = str(gallery).replace("\\", "\\\\").replace('"', '\\"').replace("`", "\\`").replace("$", "\\$").replace("%", "%%")
            desktop = ("[Desktop Entry]\nType=Application\nName=THE BLACK AGENCY — Desktop Collection\n"
                       "Comment=Preview the installed TBA desktop assets and installation guide\n"
                       f'Exec=xdg-open "{quoted}"\nIcon=preferences-desktop-wallpaper\nTerminal=false\n'
                       "Categories=Settings;DesktopSettings;\nStartupNotify=false\n")
            plan[self.paths.data / "applications/tba-desktop-collection.desktop"] = (desktop.encode(), 0o644)
        return plan

    def setting_plan(self, profile: dict, args: argparse.Namespace) -> list[tuple[str, str, str]]:
        plan = []
        background = "org.gnome.desktop.background"
        interface = "org.gnome.desktop.interface"
        wallpaper = self.source(profile["wallpaper"])
        if not wallpaper.is_file():
            raise DesktopError(f"Wallpaper is missing: {profile['wallpaper']}")
        uri = (self.paths.payload / profile["wallpaper"]).as_uri()

        def add(schema: str, key: str, value: str, required: bool = False) -> None:
            if not self.settings.exists(schema, key):
                if required and not args.dry_run:
                    raise DesktopError(f"Required desktop schema/key unavailable: {schema} {key}")
                self.messages.append(f"Skipped unavailable setting: {schema} {key}")
                return
            if not self.settings.writable(schema, key):
                raise DesktopError(f"Desktop setting is locked by policy: {schema} {key}")
            plan.append((schema, key, value))

        add(background, "picture-uri", variant_string(uri), required=True)
        add(background, "picture-uri-dark", variant_string(uri))
        add(background, "picture-options", "'zoom'")
        add(interface, "color-scheme", "'prefer-dark'")
        add(interface, "icon-theme", variant_string(profile["icon_theme"]), required=True)
        if getattr(args, "cursor", False):
            add(interface, "cursor-theme", variant_string(profile["icon_theme"]), required=True)
        if args.gtk3:
            add(interface, "gtk-theme", variant_string(profile["theme"]), required=True)
        if args.shell:
            if not self.settings.shell_enabled():
                raise DesktopError("--shell needs the already-installed and enabled GNOME User Themes extension. No extension was changed.")
            add("org.gnome.shell.extensions.user-theme", "name", variant_string(profile["theme"]), required=True)
        if args.sounds:
            add("org.gnome.desktop.sound", "theme-name", "'TBA'", required=True)
            self.messages.append("Sound theme selected; existing event-sounds preference is preserved.")
        if args.terminal:
            terminal = self.source(f"terminal/gnome-terminal-{args.profile}.json")
            config = json.loads(terminal.read_text())
            palette = config["palette"]
            if len(palette) != 16 or not all(isinstance(x, str) and len(x) in (7, 9) and x.startswith("#") for x in palette):
                raise DesktopError("Terminal palette must contain sixteen hex colors.")
            ident = str(uuid.uuid5(uuid.NAMESPACE_URL, f"https://the-black-agency.invalid/terminal/{args.profile}"))
            schema = f"org.gnome.Terminal.Legacy.Profile:/org/gnome/terminal/legacy/profiles:/:{ident}/"
            base = "org.gnome.Terminal.ProfilesList"
            if not self.settings.exists(base, "list"):
                raise DesktopError("GNOME Terminal is unavailable; omit --terminal.")
            profiles = parse_list(self.settings.get(base, "list"))
            if ident not in profiles:
                profiles.append(ident)
            add(schema, "visible-name", variant_string(config["name"]), required=True)
            add(schema, "use-theme-colors", "false", required=True)
            add(schema, "foreground-color", variant_string(config["foreground"]), required=True)
            add(schema, "background-color", variant_string(config["background"]), required=True)
            add(schema, "palette", variant_list(palette), required=True)
            add(schema, "cursor-colors-set", "true")
            add(schema, "cursor-background-color", variant_string(config["cursor"]))
            add(base, "list", variant_list(profiles), required=True)
            add(base, "default", variant_string(ident), required=True)
        return plan

    def install(self, args: argparse.Namespace) -> dict:
        state = self.load_state()
        profile = self.profiles()[args.profile]
        if getattr(args, "wallpaper", "vector") == "cinematic":
            if "cinematic" not in profile:
                raise DesktopError("This profile has no separate cinematic wallpaper.")
            profile = {**profile, "wallpaper": profile["cinematic"]}
        files = self.file_plan(profile, args.sounds)
        settings = self.setting_plan(profile, args)
        conflicts = []
        for destination in files:
            self.paths.allowed(destination)
            if destination.exists() and not destination.is_file():
                conflicts.append(f"Not a regular file: {destination}")
            old = state["files"].get(str(destination))
            if old and not matches_file(destination, old["installed"]):
                conflicts.append(f"Installed file was edited or removed: {destination}")
        for schema, key, _ in settings:
            old = state["settings"].get(schema + "|" + key)
            if old and not variants_equal(self.settings.get(schema, key), old["installed"]):
                conflicts.append(f"Installed setting was changed: {schema} {key}")
        if conflicts:
            raise DesktopError("Installation would overwrite later edits. Restore or resolve these first:\n" + "\n".join(conflicts))
        result = {"profile": args.profile, "files": len(files), "settings": len(settings), "payload": str(self.paths.payload), "dry_run": args.dry_run, "messages": self.messages}
        if args.dry_run:
            return result
        transaction = Transaction(self.paths, self.settings)
        updated = copy.deepcopy(state)
        try:
            for destination, (data, mode) in files.items():
                identity = str(destination)
                installed = {"sha256": digest(data) if isinstance(data, Path) else sha(data), "mode": mode}
                old = updated["files"].get(identity)
                if old is None:
                    original = None
                    if destination.exists():
                        backup = self.paths.backups / (sha(identity.encode()) + ".bin")
                        no_symlinks(backup)
                        if backup.exists():
                            # A prior completed restoration can leave an audit backup.
                            backup = self.paths.backups / (sha(identity.encode()) + "-" + uuid.uuid4().hex + ".bin")
                        original_mode = stat.S_IMODE(destination.stat().st_mode)
                        original_hash = atomic_write(backup, destination)
                        original = {"backup": str(backup), "sha256": original_hash, "mode": original_mode}
                    old = {"original": original, "installed": installed}
                    updated["files"][identity] = old
                if not matches_file(destination, installed):
                    transaction.file(destination, data, mode, installed["sha256"])
                old["installed"] = installed
            for schema, key, value in settings:
                identity = schema + "|" + key
                if identity not in updated["settings"]:
                    updated["settings"][identity] = {"schema": schema, "key": key, "original": self.settings.get(schema, key)}
                transaction.setting(schema, key, value)
                updated["settings"][identity]["installed"] = value
            updated["created_directories"] = list(dict.fromkeys(updated["created_directories"] + transaction.doc["created_directories"]))
            updated.update({"profile": args.profile, "version": VERSION, "status": "installed", "updated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
            warning = transaction.commit(updated)
            if warning:
                self.messages.append(warning)
        except Exception as exc:
            failures = transaction.rollback()
            detail = ("\nRecovery pending: " + "; ".join(failures)) if failures else "\nThis transaction was rolled back."
            raise DesktopError(str(exc) + detail) from exc
        return result

    def restore(self, dry_run: bool = False) -> dict:
        state = self.load_state()
        files, settings, conflicts = [], [], []
        updated = copy.deepcopy(state)
        for identity, record in state["files"].items():
            destination = Path(identity)
            try:
                self.paths.allowed(destination)
                original = record["original"]
                if matches_file(destination, original):
                    del updated["files"][identity]
                    continue
                if not matches_file(destination, record["installed"]):
                    conflicts.append(f"Preserved edited/missing file: {destination}")
                    continue
                data, mode, expected = None, 0o644, None
                if original:
                    backup = Path(original["backup"])
                    no_symlinks(backup)
                    if backup.parent != self.paths.backups or digest(backup) != original["sha256"]:
                        raise DesktopError(f"Missing or corrupt original backup: {backup}")
                    data, mode, expected = backup, original["mode"], original["sha256"]
                files.append((destination, data, mode, expected))
                del updated["files"][identity]
            except (OSError, DesktopError) as exc:
                conflicts.append(str(exc))
        setting_conflict = False
        for identity, record in state["settings"].items():
            try:
                now = self.settings.get(record["schema"], record["key"])
                if variants_equal(now, record["original"]):
                    del updated["settings"][identity]
                    continue
                if not variants_equal(now, record["installed"]):
                    conflicts.append(f"Preserved changed setting: {record['schema']} {record['key']}")
                    setting_conflict = True
                    continue
                settings.append((record["schema"], record["key"], record["original"]))
                del updated["settings"][identity]
            except DesktopError as exc:
                conflicts.append(str(exc))
                setting_conflict = True
        if setting_conflict:
            # A manually changed wallpaper URI or theme may still reference any
            # installed asset. Keep all assets until settings are resolved.
            files = []
            updated["files"] = copy.deepcopy(state["files"])
            conflicts.append("Installed assets were retained because changed desktop settings may still reference them.")
        result = {"files_to_restore": len(files), "settings_to_restore": len(settings), "conflicts": conflicts, "dry_run": dry_run, "messages": self.messages}
        if dry_run or (not state["files"] and not state["settings"]):
            return result
        transaction = Transaction(self.paths, self.settings)
        try:
            # Restore settings before removing referenced theme/wallpaper assets.
            for schema, key, value in reversed(settings):
                transaction.setting(schema, key, value)
            for destination, data, mode, expected in reversed(files):
                transaction.file(destination, data, mode, expected)
            updated["status"] = "restore-conflicts" if conflicts else "restored"
            warning = transaction.commit(updated)
            if warning:
                self.messages.append(warning)
            for name in reversed(state["created_directories"]):
                try:
                    self.paths.allowed(Path(name))
                    Path(name).rmdir()
                except (OSError, DesktopError):
                    pass
        except Exception as exc:
            failures = transaction.rollback()
            detail = ("\nRecovery pending: " + "; ".join(failures)) if failures else "\nThis restore transaction was rolled back."
            raise DesktopError(str(exc) + detail) from exc
        return result


def os_release() -> dict[str, str]:
    values = {}
    path = Path("/etc/os-release")
    if path.exists():
        for line in path.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                key, value = line.split("=", 1)
                try:
                    values[key] = shlex.split(value)[0]
                except (ValueError, IndexError):
                    values[key] = value
    return values


def doctor(engine: Engine) -> dict:
    system = os_release()
    version = system.get("VERSION_ID", "unknown")
    supported_os = system.get("ID") == "zorin" and version.split(".")[0] in {"17", "18"}
    desktop = os.environ.get("XDG_CURRENT_DESKTOP", "unknown")
    supported_desktop = "gnome" in desktop.lower().split(":")
    target = supported_os and supported_desktop
    messages = []
    if not target:
        messages.append("This package targets Zorin OS 17/18 GNOME. This host is not a confirmed target; live desktop appearance is unverified.")
    if not os.environ.get("DBUS_SESSION_BUS_ADDRESS"):
        messages.append("No session D-Bus address was detected. Apply from a terminal inside your desktop session.")
    if os.geteuid() == 0:
        messages.append("You are root. Applying or restoring is intentionally blocked; run as your normal desktop user.")
    keys = {}
    for schema, key in [("org.gnome.desktop.background", "picture-uri"), ("org.gnome.desktop.interface", "icon-theme"), ("org.gnome.desktop.interface", "color-scheme")]:
        keys[schema + " " + key] = engine.settings.exists(schema, key)
    return {"package_version": VERSION, "operating_system": system.get("PRETTY_NAME", "unknown"), "supported_os_base": supported_os, "supported_gnome_desktop": supported_desktop, "target_detected": target, "desktop": desktop, "gsettings": engine.settings.available, "schema_checks": keys, "payload_directory": str(engine.paths.payload), "state_directory": str(engine.paths.state), "pending_transaction": engine.paths.journal.exists(), "messages": messages}


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor", help="Read-only host and compatibility checks")
    sub.add_parser("status", help="Read the installation receipt")
    sub.add_parser("recover", help="Roll back an interrupted transaction, preserving conflicts")
    restore = sub.add_parser("restore", help="Restore tracked original files and desktop values")
    restore.add_argument("--dry-run", action="store_true")
    install = sub.add_parser("install", help="Install assets and apply one profile to this user")
    install.add_argument("--profile", choices=("void-black", "redline", "signal", "blackout"), default="void-black")
    install.add_argument("--wallpaper", choices=("vector", "cinematic"), default="vector")
    install.add_argument("--cursor", action="store_true", help="Apply the profile's cursor theme")
    install.add_argument("--dry-run", action="store_true")
    install.add_argument("--gtk3", action="store_true", help="Apply the optional GTK 3 theme")
    install.add_argument("--shell", action="store_true", help="Apply GNOME Shell styling through an already-enabled User Themes extension")
    install.add_argument("--sounds", action="store_true", help="Select the optional TBA event-sound theme")
    install.add_argument("--terminal", action="store_true", help="Create/select a separate TBA GNOME Terminal profile")
    return p


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        engine = Engine()
        mutation = args.command in ("install", "restore", "recover") and not getattr(args, "dry_run", False)
        if mutation and os.geteuid() == 0:
            raise DesktopError("Run as your normal desktop user, without sudo. Root installation is not supported.")
        if mutation and not os.environ.get("DBUS_SESSION_BUS_ADDRESS"):
            raise DesktopError("Run from a terminal inside your active Zorin desktop session (session D-Bus is required).")
        if args.command == "install" and mutation and "gnome" not in os.environ.get("XDG_CURRENT_DESKTOP", "").lower().split(":"):
            raise DesktopError("A GNOME desktop session was not detected. Apply from Zorin Pro/Core GNOME; Lite/Xfce and other desktops require manual use of the assets.")
        with state_lock(engine.paths) if mutation else nullcontext():
            if args.command == "doctor":
                result = doctor(engine)
            elif args.command == "install":
                result = engine.install(args)
            elif args.command == "restore":
                result = engine.restore(args.dry_run)
            elif args.command == "recover":
                result = {"conflicts": recover_transaction(engine.paths, engine.settings)}
            else:
                state = engine.load_state()
                result = {"status": state.get("status", "not-installed"), "profile": state.get("profile"), "version": state.get("version"), "tracked_files": len(state["files"]), "tracked_settings": len(state["settings"]), "state_file": str(engine.paths.ledger)}
        print(json.dumps(result, indent=2))
        return 2 if result.get("conflicts") else 0
    except (DesktopError, OSError, ValueError, KeyError) as exc:
        print(f"TBA: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
