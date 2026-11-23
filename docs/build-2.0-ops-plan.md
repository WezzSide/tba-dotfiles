# TBA // OS build 2.0 "Operations Edition": audit and plan

Date: 22-11-2026. Machine: ZENBOOK-SUX391UA (i5-10210U, 31 GB RAM, Zorin OS 18.1, kernel 7.0.0-43).
Everything under "Measured" was checked on the machine on this date.

Build 1.2 is a branded desktop. Build 1.3 (`docs/build-1.3-plan.md`) finishes the look. Build 2.0 adds what a
private intelligence and cyber-protection practice works with every day: cases, evidence, collection, analysis,
reporting and a workstation posture that fits the work. 2.0 sits on top of 1.3 and does not replace it.

## 1. Measured state that matters for 2.0

| # | Finding | Effect on 2.0 |
|---|---|---|
| 1.1 | No operations layer at all: `tba` has 12 commands, all desktop, boot or tooling. | Everything in section 3 is new. |
| 1.2 | `~/Data` is a 916 GB LUKS disk with 5.8 GB used. | Natural home for the ops root (`~/Data/ops`). |
| 1.3 | TPM 2.0 present, Secure Boot **disabled**. | F3 is possible on this hardware. |
| 1.4 | `~/luks-header.img` still sits on the disk it protects. No backup tool. Repo has no remote. | Blockers, see section 2. |
| 1.5 | Failed units: `tracker-miner-fs-3` (known) and **`tba-battery-limit.service` (new, not in the 1.3 audit)**. | Fix in 1.3. |
| 1.6 | None of these are installed: restic, age, exiftool, mat2, tor, wireguard, usbguard, auditd, tmux/zellij, pandoc, yt-dlp, sqlite3, gitleaks, shellcheck. | Package list for `tba-os-ops`. |
| 1.7 | Ollama runs but has **no models**. 31 GB RAM, CPU only. | D1 sizes models at 7–8B, 4-bit. |
| 1.8 | No SSH keys, GPG keyring empty, git author is the placeholder `tba-os-pro-18.1`. | B1 needs a signing key first. |
| 1.9 | The 1.9 GB disk swap (`/dev/dm-2`) is still active next to zram; the 1.2 checklist says it was replaced. | Case data can reach disk swap; it is encrypted (LVM on LUKS), so advisory. Remove it in 1.3. |
| 1.10 | `tba-battery-limit.service` fails with "Permission denied" writing `charge_control_end_threshold` (last boot, 21-11). | The 80 % limit is probably not applied after a reboot. Fix in 1.3. |

## 2. Blockers carried over from 1.3 (do these first)

1. H1: header backup to two USB sticks, then shred the copy in `~`.
2. H2: private remote for this repo, `.deb`s as release assets.
3. G1: `tba backup` with restic. Case data without a tested restore is not acceptable.

`tba-ops posture` reports all three as critical until they are done.

## 3. Build 2.0 scope

Priority: P0 = must be in 2.0, P1 = should, P2 = later. Effort: S (≤ 1 h), M (half a day), L (≥ 1 day).

### 3.1 A. Compartmentation

| ID | Item | Prio | Effort | Acceptance |
|---|---|---|---|---|
| A1 | Case workspaces `TBA-<year>-<nnnn>-<CODENAME>` with fixed folders and a mandatory authority and scope | P0 | — | **Done in slice 1** |
| A2 | Per-case encrypted container (gocryptfs or a LUKS file), unlocked only while the case is active | P0 | M | A closed case is unreadable while the disk is mounted |
| A3 | `tba ops open <case>`: unlocks, opens a kitty session in the case folder, a dedicated browser profile, sets the active-case indicator | P1 | M | One command to enter, one to leave |
| A4 | Obsidian vault per case (`30-analysis`) with the TBA snippet and report templates | P1 | S | Opens from A3 |

### 3.2 B. Evidence and custody

| ID | Item | Prio | Effort | Acceptance |
|---|---|---|---|---|
| B0 | Intake with SHA-256, read-only exhibits, hash-chained `custody.jsonl`, `verify` | P0 | — | **Done in slice 1** |
| B1 | Sign the chain head with an SSH key (`ssh-keygen -Y sign`) at every close and export | P0 | S | Rewriting the whole log is detectable. Today it is not: the chain shows edits, but someone with write access can rebuild it end to end |
| B2 | External anchor for the head hash (OpenTimestamps, or a mail to yourself) | P1 | S | Proof of "existed at" independent of this laptop |
| B3 | Web capture: page as single HTML + full-page PNG + response headers, straight into intake | P0 | M | One command per URL, three exhibits, one log entry each |
| B4 | Export bundle: tar + manifest + signature, encrypted with `age` to the client's key | P0 | M | Client can verify without TBA tooling |
| B5 | Retention: closing a case sets a destroy-by date; `tba ops retention` lists what is due | P1 | S | GDPR storage limitation is enforced by a list, not by memory |

### 3.3 C. Collection

| ID | Item | Prio | Effort | Acceptance |
|---|---|---|---|---|
| C1 | `tba-collect` rootless container with the passive toolset (whois, dig, exiftool, yt-dlp, a headless browser) | P0 | M | Host stays clean; the container sees one case folder only |
| C2 | Egress profile per case (direct, VPN, Tor) in its own network namespace with a kill switch | P0 | L | Leak test passes: no packet leaves outside the chosen route |
| C3 | Collection log: every command run inside C1 lands in the custody log | P1 | M | A report can state how each item was obtained |
| C4 | Scope gate: targets outside the case scope need an explicit `--out-of-scope-reason` that is logged | P1 | S | — |

### 3.4 D. Analysis

| ID | Item | Prio | Effort | Acceptance |
|---|---|---|---|---|
| D1 | Local models through Ollama (one 7–8B general, one embedding model) | P0 | S | Works with the network cable out |
| D2 | Routing by marking: `TBA-RESTRICTED` material can only go to local models; cloud CLIs refuse inside such a case | P0 | M | Test: cloud call inside a RESTRICTED case fails closed |
| D3 | Case search (local index over collection, evidence text and notes) | P1 | M | Answer cites exhibit numbers |
| D4 | Timeline and entity table built from the custody log and notes | P2 | M | — |

### 3.5 E. Reporting

| ID | Item | Prio | Effort | Acceptance |
|---|---|---|---|---|
| E0 | Report scaffold (intsum, incident, final) with marking banner and exhibit table | P0 | — | **Done in slice 1** |
| E1 | PDF export via pandoc in the 1.3 lettering, marking in header and footer on every page | P0 | M | — |
| E2 | Pre-release check: metadata stripped (mat2), no exhibit referenced that fails `verify`, marking present | P0 | S | Export refuses on any failure |

### 3.6 F. Posture

| ID | Item | Prio | Effort | Acceptance |
|---|---|---|---|---|
| F0 | `tba-ops posture`: 16 checks, exit code 2 on a critical | P0 | — | **Done in slice 1** (today: 4 pass, 4 critical, 8 advisory) |
| F1 | `tba ops mode office|field|travel`: field = USB locked by usbguard, Bluetooth off, random MAC, VPN kill switch; travel = all cases locked, no client names on screen | P0 | L | Each mode is one command and reverses cleanly |
| F2 | auditd rules on the ops root; AIDE baseline for `/boot` and `/usr/bin` | P1 | M | — |
| F3 | Secure Boot on, LUKS unlock with TPM2 + PIN (after blocker 1) | P1 | L | Evil-maid change to the boot chain stops the unlock |
| F4 | Posture in the top bar and the banner: active case, marking, mode | P1 | M | Visible at a glance during a screen share |

### 3.7 G. Packaging

| ID | Item | Prio | Effort | Acceptance |
|---|---|---|---|---|
| G1 | `tba ops ...` dispatch in the `tba` helper (one line; not added yet because `tba` is live through its symlink) | P0 | S | — |
| G2 | Package `tba-os-ops` 2.0.0 with the dependencies from 1.6 | P0 | M | Installs on a clean VM |
| G3 | Tests for the custody chain (tamper, reorder, delete, stray file) in CI | P0 | S | — |
| G4 | ISO edition "TBA // OS Operations" | P2 | L | — |

## 4. Slice 1 (built and verified today)

File: `home/.local/bin/tba-ops` (Python, standard library only, 305 lines). Not linked into `$HOME` yet; run it by path
or run `./install.sh`.

```
tba-ops setup                                   create ~/Data/ops (refuses a non-encrypted volume)
tba-ops case new <codename> --client --authority --scope [--marking]
tba-ops case list | case close <case>
tba-ops evidence add <case> <files> [--source --note]
tba-ops verify <case>                           chain + every exhibit hash + stray files
tba-ops log <case> | report <case> [--kind intsum|incident|final]
tba-ops posture [--json]
```

Verified on this machine in a throwaway root: create, intake, report and verify pass; editing one log line makes
`verify` exit 1 and name the entry. In the sandbox an altered exhibit and an unlogged file were detected as well.

## 5. Order

1. Section 2 blockers.
2. B1, G1, G3: makes slice 1 trustworthy and reachable as `tba ops`.
3. A2, B3, B4: a full case can run from intake to client hand-off.
4. C1, C2, D1, D2: collection and analysis with enforced routing.
5. E1, E2, F1: release quality and field use.
6. G2, then P1 items.

## 6. Rules built into the design

- No case without a recorded authority and scope. The tool refuses otherwise.
- Collection is passive and stays inside the scope; exceptions are logged with a reason.
- Restricted material never leaves the host. This is enforced by routing (D2), not by convention.
- Every deliverable can be verified by the client without TBA software.
