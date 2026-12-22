# TBA // OS build 1.3: task list

Written 2026-12-02. This merges `docs/build-1.3-plan.md` (IDs A–I kept as they are) with the
findings of the 2 December inspection of the ProBook (new IDs: `R` repair, `S` source, `N` new, `F` fleet).
Scope: this ProBook, the other Zorin laptops, and an ISO.

How to read a task: **Do** is what to run or make, **Done when** is the acceptance check, **Undo** is the way back.
Effort: S (≤ 1 h), M (half a day), L (≥ 1 day). Commands are written for this machine and have not been run
unless the status says so. Anything that touches the boot chain is marked **BOOT** and needs phase 1 finished first.

```sh
# used throughout
REPO=/home/gebruiker/Development/Projects/tba-os/tba-endpoints/hp-probook-i5/dotfiles/tba-dotfiles
OLD=/home/gebruiker/Development/Projects/tba-os/hp-probook-i5/dotfiles/tba-dotfiles
```

## Status of the 1.3 plan on 2 December

| ID | 1.3 item | Status | Evidence |
|---|---|---|---|
| A7 | `tokens.json` + generator | Done | `tokens.json`, `tools/tba-tokens sync` exist |
| B8 | Palette lint | Done | `tools/tba-tokens lint -q` exits 0; called by `install.sh` |
| G1 | `tba backup` (restic) | Built, **not running** | Timer link is dangling, see R2 |
| G5 | Tracker fix | Probably done | `tracker-miner-fs-3` is not failed; search not tested |
| H1 | LUKS header off the disk | Done | `~/luks-header.img` is gone; copy on the Ventoy USB per the handoff. Second USB copy not confirmed |
| H3 | Git author and signing | Partly | Author is `WezzCore`; first signed commit still open |
| H4 | gitleaks hook | Reported done | Handoff of 23 November; not re-checked |
| T4, T5 | tmux bar, MOTD | Reported done | Handoff of 23 November; not re-checked |
| H2 | Private remote + release store | Partly | Releases at `WezzSide/tba-releases`; source has no remote |
| H5 | Secure Boot + TPM2 | Partly | Secure Boot is now on; still `initramfs-tools`, no dracut |
| B7 | Assets source in the repo | Done | `assets/collection/`, recovered from Dropbox on 2 December |
| A1–A6 | Lettering | Open | `design/v2/` does not exist |
| everything else | | Open | |

Figures that changed since the 1.3 audit: 181 visible launchers, 148 without a TBA icon (coverage 18 %).

## Status on 9 December

- The source now has a private remote, `WezzSide/tba-dotfiles` (default branch `build-1.3-beta9`), so H2 is
  done for the source as well; the notes below that say "no remote" are from before that.
- I3: `checks` has run on GitHub twice, both `startup_failure` with no job started. The workflow file parses.
  A startup failure with no job usually points at the repository's Actions settings or the account's Actions
  minutes for private repos, not at the YAML (not confirmed).
- beta 9 is still not a release: the newest on `tba-releases` is `v1.3.0-beta8`. The commits of 7 December
  (BLACK VAULT preservation, terminal typography) are on top of beta 9 without a version bump.
- Drafted, not built or booted: beta 8 findings 3 (login screen) and 8 (dark wallpaper key). See I1.

## Decisions that are yours

- [ ] **D-0 Blue-grey neutrals.** Replace them with the neutral scale in `tokens.json` (changes how surfaces look in all four profiles), or keep them.
- [ ] **D-1 Repo home.** The repo has lived in `~/tba-dotfiles`, `~/projects/tba-dotfiles` and now
      `tba-os/tba-endpoints/hp-probook-i5/dotfiles/tba-dotfiles`. Pick one and do not move it again; every move breaks about 50 links.
- [ ] **D-2 Wallpaper.** Keep the personal `tba-wallpaper11.jpeg`, or go back to the day cycle (`tba wallpaper day`).
- [ ] **D-3 Other profiles.** Follow I2 (move Blackout, Redline, Signal to `tba-zorin-extras`) or keep all four in the main package.
- [ ] **D-4 Distribution.** GitHub Releases only (H2), or a signed APT repository as well (F2).
- [ ] **D-5 ISO route.** Cubic (`docs/iso.md`, installs packages) or the offline pipeline in `hp-probook-i5/iso/` (data-only overlay, no packages).
- [ ] **D-6 Zorin Pro licence.** Confirm every machine that gets a Pro-based ISO has its own Pro licence.

---

## Phase 0. Repair what broke on 1 December (do first, about 1 hour)

The repo moved on 1 December. `~/tba-dotfiles` still points at the old path, so 47 links under `~/.config` and
`~/.local` are dangling. Affected: `gtk-4.0/gtk.css`, `starship.toml`, `kitty.conf`, the `tba` command, the Void Black
shell theme, and the user units for backup, update check and Flatpak sync.

Status 2 December 18:15: R1 to R3 are done (45 links recorded in `~/.local/state/tba-repair/20261202/links-before.txt`,
none dangling afterwards). See `docs/build-1.3-phase-0-execution.md` for what was run.

- [x] **R1 Repoint the compat symlink** (S)
  - Do: `ln -sfn "$REPO" ~/tba-dotfiles`
  - Done when: `ls ~/tba-dotfiles/install.sh` works and `tba help` prints the command list.
  - Undo: `ln -sfn "$OLD" ~/tba-dotfiles`
- [x] **R2 Repair the links that hold the old absolute path** (S)
  - Why: some links (`tba-backup.service`, `tba-backup.timer`, `restic/excludes`) point straight at `$OLD`, not through `~/tba-dotfiles`.
  - Do:
    ```sh
    find ~/.config ~/.local -xtype l -lname "$OLD/*" -print0 |
      while IFS= read -r -d '' l; do t=$(readlink "$l"); ln -sfn "$HOME/tba-dotfiles/${t#"$OLD"/}" "$l"; done
    ```
  - Do not use `install.sh` for this repair: it reloads `dconf/desktop.ini` and runs `tba wallpaper day`, which overwrites the current wallpaper and settings.
  - Done when: `find ~ -maxdepth 1 -xtype l; find ~/.config ~/.local -xtype l -lname '*tba-dotfiles*'` prints nothing.
- [x] **R3 Restart the user units** (S)
  - Do: `systemctl --user daemon-reload && systemctl --user enable --now tba-backup.timer tba-update-check.timer tba-flatpak-sync.path`
  - Done when: `systemctl --user list-timers | grep tba-backup` shows a next run.
- [ ] **R4 Check the backup gap** (S)
  - Note 2 December: last snapshot before the repair: 28 November 12:39. Three runs on 2 December failed at the final step with `500 Internal Server Error` after Google Drive `RATE_LIMIT_EXCEEDED` (`defaultPerMinutePerProject`, consumer `projects/202264815644`). The `gdrive` remote has no `client_id`, so it uses rclone's shared client and its shared quota. Fix: create your own Google API client ID and set `client_id`/`client_secret` on the `gdrive` remote.
  - Note 3 December: a fourth run failed the same way (14 `rateLimitExceeded` replies, then `500` on saving the snapshot). Waiting does not help; the `gdrive` remote needs its own client ID.
  - Do: `tba-backup list` then `tba-backup run` then `tba-backup check`
  - Done when: a snapshot dated today exists. Note the date of the last one before it; that is the length of the gap.
- [x] **R5 Restore the shell theme** (S)
  - Result 2 December: decided to keep `TBA-Redline` for now; nothing changed.
  - Why: User Themes is set to `TBA-Redline`; the 1.3 audit recorded `TBA-Void-Black-Shell`.
  - Do: `gsettings set org.gnome.shell.extensions.user-theme name 'TBA-Void-Black-Shell'`
  - Done when: top bar and menu are black with red accents. If the change does not show at once, log out and in (Wayland cannot restart the shell in place).
  - Undo: set the name back to `'TBA-Redline'`.
- [x] **R6 Apply decision D-2** (S): `tba wallpaper day`, or leave the wallpaper and add the JPEG to the repo under `home/.local/share/backgrounds/`.
  - Result 2 December: `tba wallpaper day` applied.
- [x] **R7 Record the move** (S)
  - Result 2 December: signed commit `5131f17`. The handoff moved to `docs/reboot-handoff-20261123.md` so it is not linked into every account or shipped in the package.
  - Do: commit the untracked `home/tba-reboot-handoff.md`; add a "Location" section to `README.md` with decision D-1; add a check to `install.sh --check` that fails when `~/tba-dotfiles` does not resolve.
  - Done when: `git status --short` is empty.
- [ ] **R8 Refresh the package copy** (S, after R7): rebuild `tba-os-desktop` so `/usr/share/tba-os/dotfiles` matches the repo (see I1).

## Phase 1. Safety (same day)

- [x] **H2 Private remote and release store** (S, P0)
  - Result 2 December: release store is the public repo `WezzSide/tba-releases` (v1.2.0 holds the four 1.2 packages and `SHA256SUMS`). The source repo still has no remote: that repo is public and this one holds machine notes, so the source was not pushed.
  - Do: `gh repo create tba-dotfiles --private --source "$REPO" --push`, then
    `gh release create v1.2.0 "$REPO"/dist/*.deb --title "1.2.0 packages" --notes "dpkg-repack builds"`
  - Done when: `git -C "$REPO" remote -v` shows the remote and the release lists four `.deb` files.
- [x] **N1 Keep the Zorin collection backup** (S)
  - Result 2 December (beta7): its location is recorded in `README.md`. With the source recovered it is no longer the only copy of anything.
  - State: a verified archive of all three installed packages is at `dropbox:home/backups-tba-zorin/20261202/` (179 MB).
  - Do: attach `tba-zorin-backup-20261202.tar.gz` to the same release, or record its location in `README.md`. It is the only copy of the `tba-zorin-defaults` files outside this disk.
- [ ] **G1 Finish the backup task** (S, P0): after R4, run one restore test: `tba-backup restore` of a single file into `/tmp` and compare it.
  - Note 2 December: restore test done against the 28 November snapshot: `.bashrc` and `.gitconfig` restored into a scratch folder are identical to the live files (`cmp`). Still open because no snapshot has been saved since 28 November; uploads fail on Google's rate limit (see R4).
  - Done when: the restored file is identical (`cmp`).
- [ ] **H1 Second copy of the LUKS header** (S): copy `/media/gebruiker/Ventoy/TBA-OS-Backup-20261123/luks-header/` to a second USB stick.
  - Done when: `sha256sum` of the header image matches on both sticks.
- [x] **H3 First signed commit** (S): make the R7 commit signed. Done when `git log --show-signature -1` shows a good signature.
  - Result 2 December: `git log --show-signature -1` shows a good signature. Signing works through the desktop agent socket `/run/user/1000/gcr/ssh`; `SSH_AUTH_SOCK` pointed at a dead `keyring/ssh` socket in the agent session.

## Phase 2. Foundation: get the source back

- [x] **S1 Search for the original collection** (S)
  - Result 2 December: found in Dropbox at `Development/Projects/tba-zorin-final` (a second, older copy is in `Development/Projects/Project Zorin OS (TBA)`). Copied to `assets/collection/`; see `assets/README.md`.
  - Looked for: `TBA-Zorin-Desktop-1.1.0*`, `tba_desktop.py`, `build_design_assets.py`, `build_experience.py`, `IMAGE-PROMPTS.md`, `TBA-custom-assets.zip`.
  - Already searched without a hit: `/home`, `/opt`, `/srv`, `/mnt`, and the contents of the local ZIP files.
  - Still to search:
    - [ ] Dropbox (a full listing was running on 2 December; result not in yet)
    - [ ] `rclone lsf gdrive: -R --files-only --include '*TBA-Zorin*' --include '*tba_desktop.py'` and the same for `gdrive-bolky187:`, `gdrive-developer:`, `tba_cloud:`
    - [ ] The Ventoy USB (`/media/gebruiker/Ventoy`), not mounted on 2 December
    - [ ] The download in the chat or tool that generated the collection on 18 November
    - [ ] The other laptops
  - Done when: the ZIP is in `"$REPO"/assets/original/` with its SHA-256 noted, or every location is ticked and S2 starts.
- [x] **B7 / S2 Rebuild the assets source in the repo** (M, P0)
  - Result 2 December: not rebuilt but recovered. `packaging/build-assets.sh` builds from `assets/collection`; the assets package has the same file list and checksums as the installed 1.1.0-1.
  - Do, if S1 found nothing:
    1. Unpack the backup: `tar -xzf tba-zorin-backup-20261202.tar.gz`
    2. Copy `system/usr`, `system/boot`, `system/etc` into `"$REPO"/assets/root/`
    3. Copy `dpkg-info/tba-zorin-*.{postinst,postrm,preinst}` into `"$REPO"/packaging/debian/<package>/`
    4. Write `packaging/build-assets.sh`: one `dpkg-deb --build --root-owner-group` per package, control files generated from a shared `VERSION`
    5. Add `assets/root/**/*.png` handling to `.gitattributes` (Git LFS) or keep wallpapers out of Git and in the release
  - Done when: `packaging/build-assets.sh 1.1.0-3` produces three `.deb` files whose `dpkg-deb -c` listing equals `dpkg -L` of the installed packages, and `debsums`-style comparison against `dpkg-info/*.md5sums` shows no difference.
- [x] **S3 Rebuild `tba-zorin-defaults` as a package** (S): no `.deb` exists for it. Covered by step 4 above; check it separately.
  - Result 2 December: `dist/tba-zorin-defaults_1.2.1_all.deb`; its override file is byte-identical to the installed one. Not installed.
  - Done when: `dist/tba-zorin-defaults_*.deb` exists and installs on top of the current one without a diff in `gsettings`.
- [x] **S4 Package identity** (S): replace maintainer `tba@localhost`; one version for all packages; add `tba-zorin-desktop` metapackage depending on assets, boot, defaults and `tba-os-desktop`.
  - Result 2 December: maintainer `THE BLACK AGENCY <wesley@bolk.dev>`, one `VERSION` file (1.2.1), metapackage `tba-zorin-desktop`.
- [x] **B2 Surface scale in `tokens.json`** (S, P0): canvas `#0a0a0a`, surface-1/2/3, border `#31191c`. Done when `tba-tokens lint` passes and contrast for text on each surface is ≥ 4.5:1.
  - Result 2 December: superseded. The theme plan of 23 November (`os-v2/tba-software/20261123-TBA-OS-2.0-Theme-Improvement-Plan.md` §1) chose the 2.0 tokens: canvas `#050608`, accent `#FF1744`. `tokens.json` already holds the derived scale (`canvas_low` to `border_strong`) with contrast notes.
- [x] **N2 Fix the stale documents in the package** (S)
  - Result 2 December: the assets package ships `PACKAGES.md` for the Debian packages plus `COMPATIBILITY.md` and `IMAGE-PROMPTS.md`; the brand table lists Void Black; `design-tokens.json` names Inter and JetBrainsMono Nerd Font Mono. `INSTALLATION.md` stays as source documentation and `PACKAGES.md` says so.
  - `source-desktop-docs/INSTALLATION.md` describes `install.sh` and `scripts/tba_desktop.py`, which are not shipped. Replace it with a page for the Debian packages.
  - `branding/README.md` lists three profiles; add Void Black.
  - `design-tokens.json` names DejaVu Sans; the desktop uses Inter and JetBrainsMono Nerd Font.
  - Done when: no shipped document refers to a file that is not in the package.

## Phase 3. Lettering (A)

Deliverables go to `design/v2/` as described in `docs/graphics-agent-brief.md` §8.

- [ ] **A1** Primary logotype, `design/v2/logotype/primary.svg` + PNG @1x/@2x (L, P0)
  - Note 2 December: a candidate exists in `design/v2/logotype/` (generator, SVGs, PNGs; sheet in `design/v2/preview/logotype-sheet.png`). It is unticked until you accept the lettering; `design/v2/README.md` lists the decisions and what is not done.
- [ ] **A2** Variants: compact, stacked, mono, outline (M, P0)
  - Note 2 December: a candidate exists in `design/v2/logotype/` (generator, SVGs, PNGs; sheet in `design/v2/preview/logotype-sheet.png`). It is unticked until you accept the lettering; `design/v2/README.md` lists the decisions and what is not done.
- [ ] **A3** Pixel-hinted bitmaps at 16/24/32/48 px (M, P0). Done when stems sit on whole pixels at 100 % zoom.
  - Note 2 December: a candidate exists in `design/v2/logotype/` (generator, SVGs, PNGs; sheet in `design/v2/preview/logotype-sheet.png`). It is unticked until you accept the lettering; `design/v2/README.md` lists the decisions and what is not done.
- [ ] **A6** Glyph set `fonts/TBA-Mono-Caps.otf` + OFL licence (L, P1). Needed by D4 and D3.
  - Note 2 December: a candidate font exists: `design/v2/fonts/TBA-Caps.ttf` (48 glyphs, built by `build_font.py` from the logotype's constructions) with `TBA-Caps-16.pf2` and `-24.pf2` from `grub-mkfont`. Text renders correctly from 64 to 12 px with Pillow. The font is TTF, not OTF, has no kerning table, and its licence is unconfirmed (`fonts/LICENSE.md`). Unticked until you accept the lettering.
- [ ] **A4** Micro-detail layer `primary-detail.svg` (S, P1)
  - Note 2 December: a candidate exists in `design/v2/logotype/` (generator, SVGs, PNGs; sheet in `design/v2/preview/logotype-sheet.png`). It is unticked until you accept the lettering; `design/v2/README.md` lists the decisions and what is not done.
- [ ] **A5** Full-name lockup in the new lettering (M, P1)
  - Note 2 December: a candidate exists: `design/v2/logotype/fullname.svg` and `lockup.svg`, set in the same lettering. The DejaVu versions in `branding/` are not replaced. Unticked until you accept the lettering.

## Phase 4. Surfaces

Needs phase 2 (source) and, for the wordmark items, phase 3.

### Themes (B)

- [ ] **B1** Remove the blue-grey values (M, P0). Done when
  - Note 2 December: the grep list above is obsolete: it names `#ff1744` and `#050608`, which are now the brand tokens. What replaces it is theme plan TH7. Done on 2 December: the packaged Void Black profile no longer contains `#0a0a0a`, `#ff1a1a` or `#00ff41` (`grep` over the built packages finds none outside `system/grub` and `tba-thema-plan.md`). Still open: the blue-grey neutrals (`#131820`, `#394250`, `#252D38`, `#303641`, `#1B2029`, `#0B0E13`, `#9CA8B8`, `#748091`) in the GTK 3 and shell templates of all four profiles. `tokens.json` marks the same values in the user layer as `KEEP_UNTIL_OWNER_VISUAL_REVIEW`, so they were left alone.
      `grep -rIiE '#131820|#394250|#252D38|#465263|#9CA8B8|#303641|#1B2029|#0B0E13|#748091|#ff1744|#050608' assets/root/usr/share/themes home/.config/gtk-4.0` prints nothing.
- [x] **B3** Complete GTK 3 theme (L, P0). Done when `gtk3-widget-factory` shows no blue on any page; save a screenshot per page in `preview/`.
  - Result 2 December (beta6): `gtk3-widget-factory` was rendered with the source theme in a container (`tools/theme-shots/run`). The first render showed Adwaita blue on checked checkboxes and radios, the active notebook tab, the selected calendar day, links and focused entries, and Adwaita grey text views. All fixed in the GTK 3 template for the four profiles; screenshots of the three pages for Void Black and Signal are in `preview/gtk/`. What still looks bluish is the blue-grey neutral on frames and borders (decision D-0) and the colour button, whose swatch is content. Not seen in real applications.
- [ ] **B4** Complete libadwaita colour set (M, P0). Done when `gtk4-widget-factory`, Settings and Files show no blue.
  - Note 2 December (beta6): the packaged GTK 4 stylesheet only set named colours, which plain GTK 4 ignores, so `gtk4-widget-factory` was entirely Adwaita blue. It now has widget rules (17 to 62 lines) and the first page renders on the accent (`preview/gtk/gtk4-TBA-Void-Black-1.png`). Open: pages 2 and 3, and Settings and Files, which are libadwaita and take their colours from the user layer's `gtk-4.0/gtk.css`.
  - Note 2 December (beta8): pages 2 and 3 were rendered and fixed: the keyboard focus ring and the header bar's checked page button were Adwaita blue, and lists, sidebars and toolbars Adwaita grey. All three pages are in `preview/gtk/` for Void Black and Signal. Still open: Settings and Files on the live desktop, which needs the package installed.
- [ ] **B5** Full shell stylesheet in the package (M, P1). Covers notifications, quick settings, OSD, calendar, app grid, Zorin menu, end-session dialog. Done when `TBA-Void-Black` works without the user-level `TBA-Void-Black-Shell`, which is then removed from `home/`.
- [x] **N3 Icon inheritance** (S): change `Inherits=Adwaita,hicolor` to put Zorin's icon theme first in all `index.theme` files. Done when an app without a TBA icon shows the Zorin icon, not the Adwaita one.
  - Result 2 December: `Inherits=ZorinGrey-Dark,Adwaita,hicolor` in all four themes. Not checked on screen; needs the package installed.
- [x] **N4 Launcher icon by name** (S): install the mark as `tba-zorin.svg` in `hicolor/scalable/apps`; set `Icon=tba-zorin` in `tba-zorin-collection.desktop`.
  - Result 2 December: `hicolor/scalable/apps/tba-zorin.svg` and `Icon=tba-zorin`; `desktop-file-validate` passes.
- [ ] **B6** Accent colour (S, P2): GNOME 46 has no `accent-color` key. Re-check after each Zorin upgrade.

### Wallpapers and lock screen (E, D6)

- [x] **E1** Render gradients without banding: 16-bit + blue-noise dither (S, P0)
  - Result 2 December: Void Black only: Inkscape 1.4 dithers gradients, so the re-rendered wallpapers and lock screen have no rings. The other three profiles were already rendered that way. Not checked at 100 % on a 4K panel.
- [ ] **E2** Four designed day moods at 4K (M, P0)
- [ ] **E3** Wordmark from A1, four HUD corners (S, P0)
- [ ] **D6** Lock screen artwork with the detail layer (S, P0). Done when no rings are visible at 100 %.
  - Note 2 December: the banding is gone (see E1); the detail layer still needs the lettering from phase 3.
- [x] **E4** Day cycle for 16:10, ultrawide and portrait (S, P1)
  - Result 2 December (beta5): `wallpaper-day.py` accepts the wallpaper folder and picks 4k, 16:10, ultrawide or portrait from the preferred mode of the first connected display (`/sys/class/drm`); `tba wallpaper day` passes the folder. On this 1920×1080 panel it picks 4k. Tested into a scratch folder; other ratios not tried on real displays.
- [ ] **N5 Void Black cinematic wallpaper** (M, P2): the default profile is the only one without it.
- [ ] **E5** Second composition "Void Grid" and a neutral one for `tba present` (M, P2)

### Boot chain and login (D) — BOOT

Before any item here: phase 1 done, fallback kernel present, and this check list after every change:

- [ ] LUKS passphrase prompt is readable and accepts input
- [ ] Escape shows the boot messages
- [ ] The recovery entry boots
- [ ] GRUB menu visible for 5 seconds
- [ ] `tba boot classic` still switches back

- [x] **N6 Make the boot stack owned** (S)
  - Result 2 December: documented in `README.md` as files generated by the `tba-os-desktop` postinst and removed by its postrm.
  - State: two stacks exist on purpose (`tba boot pulse|classic`). `/boot/grub/tba-void-pulse` and `/etc/default/grub.d/95-tba-pulse.cfg` belong to no package; they come from `system/grub/install-theme.sh`.
  - Do: ship both from `tba-os-desktop` (postinst runs `update-grub`), or document them in `README.md` as generated files.
  - Done when: `dpkg -S /boot/grub/tba-void-pulse/theme.txt` names a package, or the README says why not.
- [ ] **N7 Install `tba-zorin-boot` 1.1.0-2** (S): `sudo apt install "$REPO"/dist/tba-zorin-boot_1.1.0-2_all.deb`. Required before any dracut work (H5). Done when `dpkg -l tba-zorin-boot` shows `1.1.0-2` and the check list above passes after one reboot.
- [ ] **D1** Plymouth text PNGs in the new lettering (M, P0). Same filenames, theme ≤ 2 MB.
  - Note 2 December: candidate files exist in `design/v2/plymouth/`: all 50 images with the same names and sizes, text in the new lettering, reds on `#FF1744`, 96 KiB, plus the script with the background and prompt colours on the tokens. Not previewed, not copied into `system/plymouth`, not booted.
- [ ] **D2** Plymouth motion per the brief (M, P0). Done when `tba boot preview` runs smoothly.
- [ ] **D4** GRUB: new background, HUD timeout scale, `.pf2` font from A6 (M, P0). `build-theme.py` v2, checked on a reboot.
  - Note 2 December (beta7): a candidate exists in `design/v2/grub/`: the generator on the tokens with TBA Caps for every label and menu entry, the theme files, two `.pf2` fonts and `mock.png`. The timeout is still a plain bar, not a HUD scale. Not installed; GRUB has not rendered it.
- [ ] **D5** GDM logo 400×72 + @2x, background with detail layer (S, P0)
  - Note 2 December: the logo exists as `design/v2/gdm/boot-wordmark.png` (400×72) and `@2x`. The background with the detail layer and the user list colours are not done; nothing is installed.
- [ ] **N8 Greeter cursor and icons** (S, P2): add a `[org.gnome.desktop.interface:GNOME-Greeter]` group to the defaults override, then `sudo glib-compile-schemas /usr/share/glib-2.0/schemas`. Done when the login screen shows the TBA cursor.
  - Note 2 December (beta7): the defaults builder has an opt-in `--greeter` (`TBA_GREETER=1 packaging/build-assets.sh`) that adds a `GNOME-Greeter` group for cursor and icon theme; an isolated schema compile confirms the effective values. Off by default, so the released package is unchanged, and never seen on a login screen.
- [ ] **D7** Classic `tba-void` with the new wordmark (S, P2)
- [ ] **D3** Glyph renderer for live Plymouth text (M, P2)

## Phase 5. Coverage (C)

- [x] **C2** About 45 symbolic icons for the top bar and quick settings (M, P0)
  - Result 2 December (beta4): 44 symbolic status icons added (wifi levels, wired, bluetooth off, volume, battery 0 to 100 with charging, brightness, microphone, camera, airplane mode, VPN, night light, keyboard, notifications off), 62 symbolic icons in all. Found and fixed on the way: the 18 symbolic icons shipped since 1.1.0 were stroke drawings, which GTK's recolouring turns into solid blobs. All symbolic icons are now outlined by Inkscape from `symbolic-source/` and were checked through `gtk-encode-symbolic-svg`. Not seen in the top bar yet.
- [x] **C1** App icons, most used first (L, P0)
  - Result 2 December (beta3): 174 of 185 visible launchers have a TBA icon in the source (the installed theme covers 38 by the same count). Sixteen pictograms were drawn (sheet, slides, pen, brush, cube, film, mic, key, map, printer, sliders, type, weather, rss, remote, clipboard), making 64, and about a hundred application names were mapped onto the set. Apps of one kind still share a pictogram (for example GIMP, Krita and OpenToonz all use the brush). The 11 uncovered launchers point at an image file by path, which no icon theme can override. Not seen in the menu yet; needs the package installed.
  - Do: regenerate the gap list with the script from the 2 December inspection (visible `.desktop` files against `scalable/apps`), sort by dash and menu favourites, then the 43 Flatpak apps.
  - Done when: coverage ≥ 50 % of visible launchers (91 of 181).
- [x] **C3** Mimetype icons in `scalable/mimetypes` (M, P1)
  - Result 2 December (beta4): `scalable/mimetypes` with 41 names (documents, spreadsheets, presentations, images, video, audio, archives, code, fonts, executables, disk images, keys, e-books) mapped onto the pictograms. Folder variants were already in `places`. Not seen in Files yet.
- [x] **C4** Cursor sizes 24/32/48/64, extra cursors, animated `wait` (S, P1). Today: 24/32/48, static.
  - Result 2 December (beta2): six shapes added (`help`, `context-menu`, `copy`, `alias`, `cell`, `vertical-text`) and `wait` is a 12-frame animation at 70 ms. 72 cursor files per theme. Checked as rendered images and by parsing the file; not tried as a live pointer.
  - Note 2 December: 64 px added, so the Xcursor files hold 24/32/48/64. Still open: the extra shapes and an animated `wait`.
- [x] **C5** Sound events: bell, screen-capture, camera-shutter, power-plug, power-unplug, battery-low, battery-caution, device-added, device-removed, trash-empty, audio-volume-change, dialog-error (M, P1). `.oga`, −16 LUFS, ≤ 400 ms.
  - Result 2 December: twelve cues added to the generator (bell, screen-capture, camera-shutter, power-plug, power-unplug, battery-low, battery-caution, device-added, device-removed, trash-empty, audio-volume-change, dialog-error), each 0.12 to 0.40 s. They are WAV like the first six, not `.oga`, and sit at the existing cues' quiet level (peaks about −20 dBFS), not −16 LUFS. Nobody has listened to them yet.
- [x] **N9 Replace icon copies with symlinks** in the `.deb` (S): aliases are full copies today. Done when the package size drops and `gtk-update-icon-cache` runs without warnings.
  - Result 2 December (beta4): the assets builder links files with identical content inside each icon theme: 1,429 links, 1,237 real files. The `.deb` barely shrinks (xz already deduplicated well) but the installed size does. The container install passes; `gtk-update-icon-cache` was not run.
- [x] **C6** Generated icon catalogue (S, P2)
  - Result 2 December (beta7): the catalogue is generated from the pictogram set and grows with it (64 now); `branding/*/icon-catalogue.svg` and `.png` are regenerated.

## Phase 6. Terminal, web and helper (T, G)

- [ ] **T2** `START-HERE.html` rebuilt on the tokens (M, P1). Also link to installed wallpapers instead of embedding them; the file is 7.4 MB today.
- [ ] **T1** kitty banner animation (M, P1)
- [x] **G2** `tba doctor` (M, P1). Add two checks from this inspection: dangling links into the repo, and `tba-backup.timer` active with a snapshot younger than 48 hours.
  - Result 2 December: `tba doctor` runs `tba-ops posture`, which gained three checks: user-layer links resolve, backup timer active, last backup under 48 h (from a stamp `tba-backup run` writes on success).
- [ ] **G4** `tba screenshot-sheet` → `preview/contact-sheet.png` (M, P1)
  - Note 2 December: `tba screenshot-sheet` runs it from the repo (beta5). `tools/contact-sheet` writes `preview/contact-sheet.png` from the artwork in the repo (wallpapers, a 100 % crop, boot splash, branding, icons, cursors, the logotype candidate). It is not wired to `tba screenshot-sheet` and does not show GTK widgets, Plymouth in motion or GRUB, so this stays open.
- [x] **G5** Confirm file search works in Files and the overview (S)
  - Result 2 December: `tracker-miner-fs-3` is active and `tracker3 search tba` returns files (50,447 indexed). Not tried in Files or the overview.
- [ ] **N10 Native Qt apps** (S, P2): Qt Flatpaks are themed through `kdeglobals`; native Qt apps are not (`QT_QPA_PLATFORMTHEME` is unset, no `qt6ct`). Decide whether any native Qt app is in use before doing this.
  - Note 2 December: native Qt apps are installed (KeePassXC, CopyQ, LibreCAD), so this applies. It needs `qt6ct` or `adwaita-qt` installed with sudo and `QT_QPA_PLATFORMTHEME` set.
- [x] **N11 Firefox** (S, P2): only if Firefox is used; Brave and Chrome are already coloured.
  - Result 2 December: not needed: Firefox is not installed and the default browser is Chrome.
- [x] **G3** `tba theme` switcher (M, P2). Depends on D-3.
  - Result 2 December (beta7): `tba theme status | void-black | redline | signal | blackout [--dry-run]` sets GTK, icons, cursor, shell theme and wallpaper together. Status and dry run were tried; no profile was actually applied, because the desktop is to stay on the Redline shell for now. It does not switch the terminal, kitty or sounds.
- [ ] **T3** Open WebUI lockup (S, P2)
- [ ] **G6** Espanso texts (S, P2, you supply the texts)

## Phase 7. Packaging and QA (I)

- [ ] **I1** `tba-zorin-*` 1.3.0 and `tba-os-desktop` 1.3.0 built from the repo (M, P0). Done when `apt install ./dist/*.deb` works on a clean Zorin 18.1 VM.
  - Note 2 December: built as `1.3.0~beta1`. `packaging/test-install.sh` installs and removes all five in a clean Ubuntu 24.04 container without errors (`docs/evidence/20261202-container-install-1.3.0-beta1.log`). A Zorin 18.1 VM and a real boot are still open, so this stays unticked.
  - Note 3 December (beta8): installed on a clean Zorin 18.1 VM with Secure Boot and LUKS (`tools/vm-test/`). Install, GRUB, the passphrase prompt, login, first-login setup, recovery and the fallback kernel work. Eight findings, the first being that Escape at the Pulse passphrase prompt shows the passphrase in clear text; see `docs/evidence/20261203-vm-zorin181-1.3.0-beta8/README.md`. Unticked until those are judged and removal and the upgrade path are tested.
  - Note 3 December (beta9): findings 1, 2, 4, 5 and 6 are fixed and re-tested in the VM, and removal of all five packages was tested (`docs/evidence/20261203-vm-zorin181-1.3.0-beta9/README.md`). Open: findings 3, 7 (now reported by `tba boot status`, not changed) and 8, a first login on beta 9, and the upgrade from the installed 1.1.0-1/1.2.0 packages. beta 9 is built in `dist/` but not published as a release.
  - Note 9 December (draft): finding 3: `tba-zorin-boot` uses a login background without the shield
    (`tools/login-background` writes `void-black-login-4k.svg`; the PNG still has to be rendered with Inkscape) and
    sets `org.gnome.login-screen logo=''` in `/etc/dconf/db/gdm.d/95-tba-login`. That the gdm system db wins over
    Zorin's logo is an assumption to check in the VM. Finding 8: `dconf/desktop.ini` sets both wallpaper keys to the
    static Void Black image before the day cycle runs. Finding 7 (recovery entries and the fallback kernel boot
    without the splash) is yours to accept or reverse. Until it is installed on the ProBook, Escape at the passphrase prompt there still shows what is typed.
- [x] **N12 Rebuild the defaults against Zorin 18.1** (S): `build-report.json` records a Zorin 17.3 image. Done when the new report names 18.1 and lists the same session names.
  - Result 2 December: the report names Zorin OS 18.1, session `zorin` / `zorin:GNOME`, 16 effective-default checks. The builder needed a fix for a malformed schema file that Zorin 18 ships.
- [ ] **I2** Apply decision D-3 (S, P1). Expected saving about 75 MB.
- [ ] **N13 Recompress wallpapers** (S): the 4K PNGs of three profiles are 6.4 MB each, Void Black's about 350 KB.
  - Note 2 December: the opposite happened for Void Black: dithering took its wallpapers from 350 KB to about 5 MB each, and the assets package from 86 MB to 103 MB. Lossless recompression gains little on dithered images; WebP or decision D-3 (extras package) are the options.
- [x] **I5** `CHANGELOG.md` and `tba --version` (S, P1)
  - Result 2 December: both exist; the version comes from `VERSION`.
- [ ] **I3** GitHub Actions: build, palette lint, shellcheck, Plymouth size check (M, P1). Needs H2.
  - Note 2 December (beta7): `.github/workflows/build.yml` is written (palette lint, shell syntax and shellcheck, collection manifest and tests, logotype in sync, Plymouth size). Every step passes when run by hand here. It has never run on GitHub because the repo has no remote (H2).

## Phase 8. Fleet and ISO (F)

- [ ] **F1 Eligibility per laptop** (S)
  - Known from `tba-endpoints/`: ProBook 440 G7 reports Zorin OS 18.1 Pro. ZBook Fury runs Windows. EliteBook Folio, ProBook 450, ProBook 640 G3, ZenBook: OS not confirmed.
  - Do: for each, record OS version, GNOME version, disk encryption and Secure Boot state in its endpoint folder.
  - Done when: each laptop is marked "target", "not Zorin" or "unknown".
- [ ] **F2 Distribution channel** (S to M, decision D-4)
  - Releases only: `tba update` downloads the latest release assets and runs `apt install`.
  - APT repository: `reprepro` with a signing key, served from a host you already run; laptops get a `.sources` file.
  - Done when: a second laptop upgrades from 1.2 to 1.3 with one command.
- [x] **F3 Per-machine runbook** (S to write, about 1 hour per laptop)
  - Result 2 December (beta7): written as `docs/install-runbook.md`, with the pre-checks, the reboot checklist, the way out of a broken splash and the undo. Not walked on a machine.
  1. `tba-backup run` or an equivalent backup; LUKS header copy off the machine
  2. `dconf dump / > ~/dconf-voor-tba.ini`
  3. `sudo apt install ./tba-zorin-desktop_*.deb` (pulls the rest)
  4. `~/tba-dotfiles/install.sh --check`, read it, then `install.sh`
  5. Reboot; run the BOOT check list from phase 4
  6. Log in; walk the checklist in `home/tba-thema-plan.md` §6
  - Undo: `dconf load / < ~/dconf-voor-tba.ini`, `sudo apt remove 'tba-zorin-*' tba-os-desktop`
- [ ] **N14 dconf locks for managed laptops** (S, P2, optional): `/etc/dconf/db/local.d/` with a lock on `color-scheme` only. Not on your own machine.
- [ ] **F4 ISO** (L, decision D-5 and D-6)
  - Cubic route: follow `docs/iso.md` with the 1.3.0 packages; add the installer slide here (`welcome.html` from `tba-zorin-boot`; it is absent on the installed system because ubiquity is not installed).
  - Pipeline route: `hp-probook-i5/iso/…/build-tba-iso.sh` accepts only data files under `etc/tba-os/`, `usr/share/tba-os/` and `usr/share/backgrounds/tba-os/`. It cannot install the packages, so it needs a first-boot installer or an extension of the overlay rules.
  - Note 3 December: built without Cubic by `packaging/build-iso.sh` from the Zorin 18.1 Core ISO (so D-6 does not apply to it): `~/.local/share/tba-iso/TBA-OS-1.3.0-beta9-zorin18.1-amd64.iso`. See `docs/iso.md`.
- [ ] **I4** Test the ISO in a VM (L, P2). Done when: boot, install, reboot, login and banner work without manual steps, with Secure Boot on and with disk encryption chosen in the installer.
  - Note 3 December: boot with Secure Boot, install with encryption, reboot, passphrase prompt, login and first-login setup pass in a VM (`docs/evidence/20261203-iso-1.3.0-beta9/README.md`). Not started through Ventoy and not on real hardware, so this stays open.

## Phase 9. Security (H) — BOOT

- [ ] **H5 Reconcile the dracut and TPM plan** (L, P2)
  - State: the handoff of 23 November planned dracut first and Secure Boot after. Secure Boot is on now, dracut is not installed, and `initramfs-tools` is still in use.
  - Do: `sudo cryptsetup luksDump /dev/nvme0n1p3 | grep -A3 -i token` to see whether a TPM keyslot exists; then follow `system/dracut/README.md`. N7 comes first.
  - After any keyslot change: a fresh LUKS header copy to both USB sticks.
- [ ] **H6** Your actions: log in to `codex`, `gemini`, `aider`; confirm the Krita and OBS themes; walk checklist §5/§6.

---

## Not merged here

These exist under `tba-endpoints/hp-probook-i5/` and were not read in full for this list:
`os-v2/tba-software/20261123-TBA-OS-2.0-Theme-Improvement-Plan.md`, `os-v3/` (v3 start pack), `launcher/`, `native/`, and
`docs/build-2.0-ops-plan.md`. Check them for overlap before starting phases 4 to 6.
