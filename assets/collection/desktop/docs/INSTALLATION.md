# Install THE BLACK AGENCY desktop collection

Version **1.1.0** · Intended desktop: **Zorin OS 17/18 Pro or Core with GNOME**.

This package customises an existing installation. It contains no Zorin OS installer, operating-system image, or Pro licence. The artwork can also be used manually on other desktops. The automated desktop settings are designed for GNOME and have not been exercised in a live Zorin session during this build. See [COMPATIBILITY.md](COMPATIBILITY.md) for the tested scope and version limits.

## Start with the preview

Open `START-HERE.html` in your browser. It is a local gallery; it needs no account or server. Keep the extracted package together so its relative image links work.

## Standard installation

Extract the ZIP, open a terminal **inside the extracted `TBA-Zorin-Desktop-1.1.0` folder**, and run these commands as your normal desktop user:

```bash
python3 scripts/tba_desktop.py doctor
bash install.sh --profile redline --dry-run
bash install.sh --profile redline
```

The first command checks the host without changing it. The dry run validates the package, checks available settings, and reports the planned file and setting counts without creating installation state. The last command applies the selected profile. Do not run these commands with `sudo`.

Choose one profile:

| Profile argument | Visual direction |
| --- | --- |
| `void-black` | Default. Near-black with red focus and green status accents |
| `redline` | Dark surfaces with the signature red accent |
| `signal` | Dark surfaces with a cyan accent |
| `blackout` | Restrained, neutral dark presentation |

The standard installation copies the assets into your user account, selects the profile's wallpaper and icon theme, and requests the desktop's native dark colour scheme where that setting is available. It adds a **THE BLACK AGENCY — Desktop Collection** launcher for the local gallery. Existing Zorin layouts remain under Zorin Appearance's control.

Close and reopen applications to refresh their icons. Some desktop elements may need a sign-out/sign-in before they pick up all changes. Use the normal Zorin Appearance interface to choose the panel and menu layout you prefer.

## Optional visual layers

Apply optional layers explicitly. You can combine supported options in a single command:

```bash
bash install.sh --profile redline --gtk3 --terminal --sounds --dry-run
bash install.sh --profile redline --gtk3 --terminal --sounds
```

| Option | Effect and requirement |
| --- | --- |
| `--cursor` | Applies the selected cursor theme and records the previous value for restoration. |
| `--wallpaper cinematic` | Uses the legacy artwork for Redline, Signal or Blackout. The default is the 4K vector export. |
| `--gtk3` | Sets the GTK theme preference to the profile's supplied theme. Intended for GTK 3 applications; GTK 4/libadwaita appearance is not guaranteed. No global GTK 4 CSS is injected. |
| `--terminal` | Creates a separate named GNOME Terminal profile, adds it to your existing profile list, and selects it as the default. Existing profile contents are preserved. GNOME Terminal schemas must already be installed. |
| `--sounds` | Registers and selects the TBA sound theme. Your existing event-sounds enabled/disabled preference is preserved. Individual applications may use their own sounds. |
| `--shell` | Applies the supplied GNOME Shell styling through the already-installed and enabled **User Themes** extension. The installer does not install or enable extensions. This option stops before changes if that requirement is unmet. Shell styling is experimental until visually checked on your exact Zorin/GNOME build. |

To evaluate the Shell layer after you have enabled a compatible User Themes extension:

```bash
bash install.sh --profile redline --shell --dry-run
bash install.sh --profile redline --shell
```

Select your preferred Zorin layout through Zorin Appearance. Layout-specific selectors and extension styling can vary between releases; choose native styling if an experimental layer does not fit your desktop.

## Change profiles

```bash
bash install.sh --profile signal --dry-run
bash install.sh --profile signal
```

The original pre-installation baseline is retained when you switch profiles. Repeat any optional flags you want switched too, such as `--gtk3` or `--terminal`. Omitting a flag leaves that previously applied optional layer as it is.

If you changed a managed wallpaper, setting, or file after installing, a later installation will stop instead of overwriting that edit. Restore or resolve the reported item before retrying. The package has no force-overwrite mode.

## Restore the previous appearance

Run from the original extracted package:

```bash
bash uninstall.sh --dry-run
bash uninstall.sh
```

The restore operation compares current files and settings with its recorded installed values. Unchanged installed files are removed or replaced with their pre-installation copies, including the original file permissions. Managed desktop settings are returned to their original **effective values**. This restores what you saw before installation; it does not promise to reproduce whether each original GSettings value was a default or an explicit user override.

Later edits are preserved and reported as conflicts. If a changed desktop setting might still reference an installed wallpaper, icon, or theme, all installed assets are retained until those setting conflicts are resolved. This avoids leaving a preserved wallpaper choice pointing to a deleted file.

To resolve a conflict, use your normal desktop settings to select the original value, or compare the recorded original and installed values in the state receipt. Run the restore command again after resolving it. For an edited file, compare it with the original backup before deciding what you want to keep. Audit backups remain in the state directory; unrelated user files are never part of the restore operation.

## Status and interrupted-operation recovery

```bash
python3 scripts/tba_desktop.py status
```

An interrupted install or restore leaves a write-ahead transaction journal. Once no other TBA operation is running, use:

```bash
python3 scripts/tba_desktop.py recover
```

Recovery rolls that transaction back to its starting state. It preserves any files or settings changed after the interruption and reports them for review. A nonblocking operation lock prevents two active apply/restore/recover commands from changing the same user installation at once.

## File locations

The following defaults respect absolute `XDG_DATA_HOME` and `XDG_STATE_HOME` overrides:

| Purpose | Default location |
| --- | --- |
| Complete installed asset collection and gallery | `~/.local/share/tba-zorin/1.1.0/` |
| Selected theme | `~/.local/share/themes/TBA-<Profile>/` |
| Selected icon theme | `~/.local/share/icons/TBA-<Profile>/` |
| Optional sound theme | `~/.local/share/sounds/TBA/` |
| Gallery launcher | `~/.local/share/applications/tba-desktop-collection.desktop` |
| Original values, file hashes, transaction journal and backups | `~/.local/state/tba-zorin/` |

The installer refuses symbolic links in managed destination paths. An existing linked theme or data directory must be handled manually; there is no automatic redirection through that link. Source-package symbolic links are also rejected.

## What the automated installation does not configure

Bootloader, Plymouth activation, login-manager resources, kernel settings, repositories, packages, networking, firewall policies, services, shell startup files, and automatic startup are outside this user-local installation. Any boot or login artwork supplied elsewhere in the collection remains an asset for a separate, version-specific integration.

## Requirements and troubleshooting

Python 3.10 or newer, Bash, and GNOME's `gsettings` command must already be present. No dependencies are downloaded. Apply from a terminal inside your active GNOME desktop session so session D-Bus is available. Root, `sudo`, non-GNOME sessions, and missing session D-Bus are rejected for an actual installation.

If `doctor` does not confirm Zorin 17/18 GNOME, use the artwork manually or assess the exact desktop before applying it. A successful dry run on a different host checks the package and any available schemas; it is not proof of Zorin visual compatibility.

If an application ignores the palette, retain its native dark mode. The standard profile deliberately leaves application-specific styling under the application's control. If settings are locked by an administrator, the installer reports the locked key and stops before writes.

Exit code `0` indicates success, `1` indicates an error, and `2` indicates preserved restore/recovery conflicts. Errors before the transaction commit trigger rollback; a temporary-backup cleanup problem after commit is reported as a warning rather than as a rollback.

## Validation scope

The test suite uses temporary directories and a mocked settings backend. It covers original backups and permissions, clean restore, profile switching, repeated installation, changed-file and changed-setting preservation, wallpaper dependency retention, symlink refusal, injected failures, interruption recovery, concurrent-operation locking, optional Shell gating, terminal-profile round trips, and policy locks. It does not launch a live Zorin desktop or establish the final visual appearance of every application.

To run those checks without changing desktop settings:

```bash
python3 -m unittest discover -s tests -p test_installer.py -v
```
