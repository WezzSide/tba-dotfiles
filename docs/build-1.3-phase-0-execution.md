# Build 1.3 phase 0 and 1: execution plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Repair the links and user units that broke when the repo moved on 1 December, prove the backup works again, and make the two planning documents agree.

**Architecture:** `~/tba-dotfiles` is the one compat symlink every other link goes through. Repoint it, rewrite the links that bypass it, restart the units, then add a guard so the next move is caught by `install.sh --check`. `install.sh` itself is not used for the repair because it reloads `dconf/desktop.ini` and runs `tba wallpaper day`.

**Tech stack:** bash, systemd user units, restic over rclone, git.

**Spec:** `docs/build-1.3-tasklist.md` (phases 0 and 1) and `tba-os/TBA-os-desktop-collection-next-level-plan.md`.

```sh
REPO=/home/gebruiker/Development/Projects/tba-os/tba-endpoints/hp-probook-i5/dotfiles/tba-dotfiles
OLD=/home/gebruiker/Development/Projects/tba-os/hp-probook-i5/dotfiles/tba-dotfiles
STATE=~/.local/state/tba-repair/20261202
```

## Global constraints

- Nothing in the boot chain is touched: no `update-grub`, no `update-initramfs`, no Plymouth change, no package install.
- No `sudo`.
- `install.sh` is not run without `--check`.
- Wallpaper and shell theme stay as they are until decisions D-2 and R5 are made.
- Every changed link is recorded in `$STATE/links-before.txt` first, so the repair can be reversed.

## Measured on 2 December, before the repair

| Item | Value |
|---|---|
| Real repo path | `$REPO` (the links miss the `tba-endpoints/` segment) |
| Dangling links through `~/tba-dotfiles/` | 32 |
| Dangling links holding `$OLD` directly | 13, including `~/tba-dotfiles`, `~/Development/Projects/tba-dotfiles` and two inside `tba-endpoints/hp-probook-i5/` (`os-v2/tba-reboot-handoff.md`, `theme/tba-thema-plan.md`) |
| Link targets missing from the repo | 0, so repointing is enough |
| `tba-backup.timer`, `tba-update-check.timer` | Listed, no next run |
| Shell theme, wallpaper | `TBA-Redline`, personal `tba-wallpaper11.jpeg` |
| Repo | `master`, no remote, two untracked files, `commit.gpgsign=true` |

## Review focus

1. A link is a real file by now (an app replaced the dangling link): the rewrite must only touch symlinks. Covered by `-xtype l` in tasks 2 and 3.
2. `~/tba-dotfiles` is a real directory on another machine (the README clones there): the guard in task 6 must pass in that case and must never run `ln` into it.
3. The backup repository is unreachable or locked after ten days idle: task 5 stops at `list` and reports, it does not run `unlock` or `init`.
4. `tba-backup run` covers `~/projects` but the projects moved to `~/Development/Projects`: reported as a finding, not changed here (see "Left for you").
5. The Flatpak sync unit fires on enable and rewrites overrides: expected, it ran this way before 1 December.

---

### Task 1: Record the state

- [ ] `mkdir -p "$STATE"`, then write every dangling link with its target to `$STATE/links-before.txt` (`find ~ -xtype l \( -lname "$HOME/tba-dotfiles*" -o -lname "$OLD*" \) -printf '%p\t%l\n'`, excluding `~/Cloud` and `~/Data`).
- [ ] Done when: the file has 45 lines.

### Task 2: Repoint the compat symlinks (R1)

- [ ] `ln -sfn "$REPO" ~/tba-dotfiles`
- [ ] `ln -sfn "$REPO" ~/Development/Projects/tba-dotfiles`
- [ ] Done when: `~/tba-dotfiles/install.sh` exists and `tba help` prints the command list.
- Undo: `ln -sfn "$OLD"` on both.

### Task 3: Rewrite the links that bypass the compat symlink (R2)

- [ ] For every dangling symlink whose target starts with `$OLD/`, replace the target with `$HOME/tba-dotfiles/<rest>`. Search `~/.config`, `~/.local` and `tba-os/tba-endpoints/hp-probook-i5` (not only the first two, as R2 in the task list says).
- [ ] Done when: `find ~ -xtype l -lname '*tba-dotfiles*'` (excluding `~/Cloud`, `~/Data`) prints nothing.
- Undo: restore from `$STATE/links-before.txt`.

### Task 4: Restart the user units (R3)

- [ ] `systemctl --user daemon-reload`
- [ ] `systemctl --user enable --now tba-backup.timer tba-update-check.timer tba-flatpak-sync.path`
- [ ] Done when: `systemctl --user list-timers` shows a next run for both TBA timers and `systemctl --user --failed` lists no `tba-` unit.

### Task 5: Close the backup gap (R4, G1)

- [ ] `tba-backup list`; note the date of the newest snapshot. Stop here if it fails.
- [ ] `tba-backup run` (background; it uploads).
- [ ] `tba-backup list` again. Done when a snapshot dated 2026-12-02 exists.
- [ ] Restore test: restore `~/.zshrc` from `latest` into the scratch directory and `cmp` it with the live file. Done when `cmp` is silent.
- [ ] `tba-backup check`. Done when it reports no errors.

### Task 6: Guard against the next move (R7, without the commit)

**Files:** modify `install.sh` (after the `run()` helper), modify `README.md` (new "Location" section before "Layout").

- [ ] In `install.sh`: if `readlink -f ~/tba-dotfiles` is not `$REPO`, say so. With `--check`: exit 1. Without: recreate the link when `~/tba-dotfiles` is absent or a symlink; stop with exit 1 when it is a real directory.
- [ ] Test: `./install.sh --check` reaches the palette step now; with `HOME` pointed at an empty scratch directory it exits 1 at the guard and names the path.
- [ ] `README.md` "Location": the current path, the two compat links, and the one-line repair (`ln -sfn`, then task 3's rewrite). D-1 stays open; the section says so.

### Task 7: Make the next-level plan agree with its own corrections

**Files:** modify `tba-os/TBA-os-desktop-collection-next-level-plan.md`.

- [ ] Summary item 1 and Advanced configurations §1: two boot stacks are deliberate; the remaining work is ownership of `/boot/grub/tba-void-pulse` (N6) and the 1.1.0-2 upgrade (N7).
- [ ] Remove the weekly Dropbox timer (§8, priority row 14, Quick wins); point at `tba-backup`.
- [ ] Suggestions table and "Build and extend": mark what exists (day-cycle wallpaper, Flatpak sync, `kdeglobals`, Brave and Chrome, token generator and lint).
- [ ] Replace "locate the ZIP" as a prerequisite with S1/S2 (search, then rebuild from the installed files).
- [ ] Fix "the task list is in Task list" to link `docs/build-1.3-tasklist.md`; add a "Repaired on 2 December" note with the results of tasks 2 to 5.
- [ ] Tick R1 to R4 in `docs/build-1.3-tasklist.md`.

---

## Left for you

These are held back on purpose; each needs a choice, a credential or hardware.

| Item | Why it waits |
|---|---|
| R5 shell theme to `TBA-Void-Black-Shell` | Visible change; the next-level plan lists Redline as an open question |
| R6 / D-2 wallpaper | Your choice between the personal JPEG and the day cycle |
| Commit of tasks 6 and 7 plus the two untracked files (R7, H3) | Signing key is passphrase-protected; first signed commit |
| H2 private GitHub remote and release with the `.deb` files | Publishes to an external service |
| H1 second LUKS header copy | Needs both USB sticks |
| Backup scope | `tba-backup run` still names `~/projects`; this repo now lives under `~/Development/Projects`, which is not backed up |
| R8 rebuild `tba-os-desktop` | Needs `sudo apt install` |
| Everything marked BOOT | Phase 1 first |
