# THE BLACK AGENCY: thema-aanpassingen na de upgrade naar Zorin OS 18

Opgesteld: 19-11-2026. Stijl: **Void Black** (bevestigd 19-11-2026).
Bronbestanden: pakket `tba-zorin-assets` 1.1.0 (`/usr/share/tba-zorin/`, `/usr/share/themes/TBA-*`, `/usr/share/icons/TBA-*`).

## 0. Controles direct na de herstart
- [x] Versie is Zorin OS 18 (`cat /etc/os-release`)
- [x] TBA-pakket is er nog (`dpkg -l tba-zorin-assets`); zo niet, eerst terugzetten
- [x] Extensie `user-theme` staat nog aan (nodig voor het thema van de bovenbalk)
- [x] Zorin Taskbar en de app-indicator werken nog
- [x] Huidige instellingen vastleggen als back-up (`dconf dump / > ~/dconf-voor-tba.ini`)

## 1. Eén stijl overal (zonder sudo)
- [x] Vensters (GTK): TBA-Redline → **TBA-Void-Black**
- [x] Iconen: TBA-Blackout → **TBA-Void-Black**
- [x] Muisaanwijzer: TBA-Signal → **TBA-Void-Black**
- [x] Bovenbalk/shell: TBA-Void-Black (controleren)
- [x] Achtergrond: `void-black-vector-4k.png` (controleren)
- [x] Geluiden: TBA (controleren)

## 2. Ontbrekende onderdelen (zonder sudo)
- [x] Donkere modus aan (`color-scheme` → `prefer-dark`), zodat nieuwere (libadwaita-)apps ook zwart worden
- [x] Vergrendelscherm: `void-black-lockscreen-4k.png`
- [x] Profielfoto: `branding/void-black/avatar-512.png`
- [x] Terminalprofiel "TBA Void Black" met kleuren uit `terminal/gnome-terminal-void-black.json`
- [x] Lettertype JetBrains Mono: zat al in Zorin 18; staat in terminal en VS Code
- [x] Optioneel: Starship-prompt met `terminal/starship-void-black.toml` (binary in ~/.local/bin, config ~/.config/starship.toml, init in ~/.bashrc)

## 3. Apps
- [x] VS Code: donker kleurthema in TBA-kleuren (canvas #0a0a0a, accent #ff1a1a, status #00ff41)
- [x] Obsidian: snippet `tba-void-black` in vault `~/Documents/wesley@bolk.online/.obsidian/snippets/`, aangezet + donker thema (19-11-2026). Back-up: `appearance.json.voor-tba`
- [x] Chrome: donker + eigen kleur #0a0a0a via Preferences, 19-11-2026. Back-up: `~/.config/google-chrome/Default/Preferences.voor-tba` (terugzetten met Chrome dicht)

## 3b. Uitbreidingen (19-11-2026, zonder sudo)
- [x] Libadwaita-apps (Instellingen, Bestanden, enz.) in TBA-kleuren via `~/.config/gtk-4.0/gtk.css` (verwijderen = terug naar Adwaita)
- [x] Flatpak-apps (~38) krijgen TBA-thema, -iconen en -cursor via `~/.local/bin/tba-flatpak-sync` (opnieuw draaien na update van `tba-zorin-assets`; terugdraaien: `flatpak override --user --reset`)
- [x] GNOME Teksteditor: kleurschema "TBA Void Black" (`~/.local/share/gtksourceview-5/styles/tba-void-black.xml`; terug: `gsettings set org.gnome.TextEditor style-scheme Adwaita`)
- [x] Automatisch `tba-flatpak-sync` na pakketupdate via `~/.config/systemd/user/tba-flatpak-sync.path` (uitzetten: `systemctl --user disable --now tba-flatpak-sync.path`)
- [x] Brave: donker + eigen kleur #0a0a0a (klassiek i.p.v. GTK) via Preferences, 19-11-2026. Back-up: `~/.config/BraveSoftware/Brave-Browser/Default/Preferences.voor-tba` (terugzetten met Brave dicht)
- [x] Qt-Flatpaks op KDE-runtime (Kdenlive, VLC, FreeCAD, Mixxx, Scribus, OpenToonz, Deskflow, EasyEffects): KDE-schema "TBA Void Black" via `~/.config/kdeglobals` + `~/.local/share/color-schemes/TBAVoidBlack.colors` en per-app overrides (QT_QPA_PLATFORMTHEME=kde, Breeze). Terug: `rm ~/.config/kdeglobals` en per app `flatpak override --user --reset <app-id>` (let op: dat wist ook de algemene TBA-override niet, die staat los)
- [x] Krita: schema klaargezet; in Krita kiezen via Instellingen → Thema → "TBA Void Black" — thema voorgeselecteerd via config (`kritarc` / OBS `global.ini`, 23-11-2026); nog niet visueel geverifieerd, zo niet: handmatig kiezen
- [x] OBS: variant klaargezet; in OBS kiezen via Instellingen → Weergave → Thema Yami, stijl "TBA Void Black" — thema voorgeselecteerd via config (`kritarc` / OBS `global.ini`, 23-11-2026); nog niet visueel geverifieerd, zo niet: handmatig kiezen
- [x] LibreOffice: weergave Donker + kleurenschema "TBA Void Black" (donkere pagina #121317). Back-up: `~/.config/libreoffice/4/user/registrymodifications.xcu.voor-tba` (terugzetten met LibreOffice dicht)

## 4. Systeemniveau (met sudo)
- [x] Opstartscherm (Plymouth): al actief via pakket `tba-zorin-boot` (thema `tba-void`) met `boot/void-black/` (logo en "TBA // OS")
- [x] Inlogscherm (GDM): achtergrond via `tba-zorin-boot`, logo = boot-wordmark.png (back-up: /etc/gdm3/greeter.dconf-defaults.voor-tba)
- [x] Optioneel: GRUB-menu donker (al actief via `tba-zorin-boot`) met TBA-achtergrond

## 5. Afsluiten
- [ ] Uitloggen en opnieuw inloggen, alles nalopen (bovenbalk, menu, instellingen, terminal, vergrendelscherm)
- [ ] Bij problemen terugdraaien met `dconf load / < ~/dconf-voor-tba.ini`

## 6. Vervolgplan (na opnieuw inloggen, 19-11-2026)
Zelf nalopen, en daarna aan Claude doorgeven wat niet klopt:
- [ ] Bovenbalk, Zorin-menu en taakbalk zwart met rode accenten (#ff1a1a)
- [ ] Muisaanwijzer en iconen TBA-Void-Black (ook in Bestanden)
- [ ] Instellingen en Bestanden (libadwaita) in TBA-kleuren
- [ ] Terminal: profiel "TBA Void Black", JetBrains Mono, Starship-prompt
- [ ] Vergrendelscherm (Super+L): `void-black-lockscreen-4k.png`
- [ ] Inlogscherm: TBA-achtergrond en -logo
- [ ] Brave en Chrome: bovenbalk #0a0a0a (zo niet: kleur zelf kiezen via "Aanpassen")
- [ ] Obsidian: zwart canvas, rode accenten (Instellingen → Weergave → CSS-fragmenten: tba-void-black aan)
- [ ] Een Flatpak-app (bijv. Kdenlive of VLC) en LibreOffice openen: donker in TBA-stijl
- [x] Krita en OBS: thema zelf kiezen (zie 3b) — thema voorgeselecteerd via config (`kritarc` / OBS `global.ini`, 23-11-2026); nog niet visueel geverifieerd, zo niet: handmatig kiezen

Daarna (met Claude):
- [ ] Afwijkingen oplossen; bij grote problemen terug met `dconf load / < ~/dconf-voor-tba.ini`
- [ ] Na een week zonder problemen: back-ups (`*.voor-tba`, `~/dconf-voor-tba.ini`) eventueel opruimen
- [ ] Inloggen bij `codex`, `gemini` en `aider` (zie hieronder)

## Nog openstaand van eerder
- [ ] Inloggen bij `codex`, `gemini` en `aider`
- [ ] Firmware: niets meer te doen (KEK-update niet beschikbaar en Secure Boot staat uit)

## 7. Grafische extra's en tooling (19-11-2026, na herstart)
- [x] Geanimeerd opstartscherm **TBA Void Pulse** (`/usr/share/plymouth/themes/tba-void-pulse`): kloppende gloed om het schild, glitch-flitsen, scanlijn, HUD-hoeken, voortgangsbalk met percentage, boot-log (0x01–0x06 met OK/BUSY), eigen TBA-wachtwoordscherm voor LUKS ("VAULT LOCKED", Caps Lock-waarschuwing), aparte schermen voor afsluiten/herstarten/updates. Getest in een venster (schermafdrukken bekeken).
  - Status: `tba boot status` · Voorbeeld in venster: `tba boot preview` · Terug naar het oude statische scherm: `tba boot classic`
  - Noodgeval (scherm blijft zwart): wachtwoord blind typen + Enter werkt altijd; daarna `tba boot classic`
- [x] Terminalbanner `~/.local/bin/tba-banner`: schedel (chafa) + gebruiker, systeem, uptime, geheugen-/schijfbalk, LUKS-status, accu, IP, docker/ollama, wisselende tip. Volledig in een nieuw terminalvenster, één regel in VS Code, niet in geneste shells. Uit: `export TBA_BANNER=0`
- [x] Shell-laag `~/.config/tba/shell.bash` (geladen vóór Starship in ~/.bashrc; back-up `~/.bashrc.voor-tba-shell`)
- [x] Tools (apt): eza (`ll`, `lt`, `la`), bat (`cat`, man-pagina's), fzf (Ctrl+R / Ctrl+T / Alt+C), zoxide (`z`), fd, btop, git-delta, chafa; tldr via uv (tealdeer uit Ubuntu is kapot en verwijderd)
- [x] TBA-kleuren voor eza, bat (`~/.config/bat/themes/TBA-Void-Black.tmTheme`), fzf, btop (`~/.config/btop/themes/tba-void-black.theme`), delta (in `~/.gitconfig`)
- [x] Helper `tba` (`tba help`): banner, tools, boot status|pulse|classic|preview, battery, update, sync
- [x] Geschiedenis: 50.000 regels, gedeeld tussen open terminals

## 7b. Shell-thema volledig (19-11-2026)
- [x] Overzicht/app-raster was licht met stippen: het pakket-shellthema bevat alleen overrides. Nu `TBA-Void-Black-Shell` (~/.local/share/themes) = ZorinGrey-Dark + TBA-overrides + Void Black-overzicht

## 8. Suggesties (optioneel; ★ = aanrader, inspanning: S/M/L)

### Accu en prestaties
- [x] ★ **Laadlimiet 80%** (S): de firmware ondersteunt het, staat nu op 100%. `tba battery 80`
- [x] ★ **Accuweergave kapot** (M) — opgelost: op 23-11-2026 meldt kernel 7.0.0-43 weer `capacity`/`charge_full` (70%, gezondheid 91%, 208 cycli); oorspronkelijke melding:: de kernel 7.0.0-43 meldt geen `capacity`/`energy_full` (GNOME toont 0%). Oudere kernel proberen via GRUB → Advanced; anders BIOS-update (ASUS EZ Flash) of bugrapport bij Ubuntu
- [x] **zram i.p.v. 1,9 GB swap op schijf** (S): sneller bij grote Ollama-modellen. `sudo apt install systemd-zram-generator`
- [x] **Docker pas starten bij gebruik** (S): scheelt ~1,5 s en geheugen. `sudo systemctl disable docker.service && sudo systemctl enable docker.socket`
- [x] **Postfix uitzetten** als je geen lokale mail gebruikt (S, ~1 s): `sudo systemctl disable --now postfix`
- [x] Ollama: `OLLAMA_KEEP_ALIVE=5m` zodat modellen het RAM weer vrijgeven (S) — is al de standaard, niets aangepast

### Beveiliging
- [x] ★ **Back-up van de LUKS-header** naar een USB-stick (S). Zonder header is de schijf bij beschadiging onherstelbaar: `sudo cryptsetup luksHeaderBackup /dev/nvme0n1p3 --header-backup-file luks-header.img`
  - ⚠ `~/luks-header.img` staat nog op de versleutelde schijf zelf: naar USB kopiëren, daarna `sudo shred -u ~/luks-header.img`
- [x] ★ **Firewall aan** (S): `sudo ufw enable` (Zorin heeft ook de GUI `gufw`)
- [x] ★ **Back-ups** (M) — klaar 23-11-2026: eerste snapshot 819e64d7 op Google Drive, `tba-backup.timer` dagelijks 12:30 aan, repo gecontroleerd; restic-wachtwoord door gebruiker buiten de laptop bewaard. Eerder voorbereid: `tba-backup` (restic via rclone naar Google Drive, scope drive.file), dagelijkse timer `tba-backup.timer` (nog niet aangezet); open: Google-login (`tba-backup setup`), `tba-backup init`, wachtwoord uit `~/.config/restic/password` buiten deze laptop bewaren, dan `systemctl --user enable --now tba-backup.timer`. Oorspronkelijk:: Déjà Dup of restic naar externe schijf/cloud, met timer
- [x] Git-identiteit + commit-ondertekening met SSH-sleutel (S) — user.name WezzCore, sleutel `~/.ssh/id_ed25519_signing` (met wachtwoordzin), `commit.gpgsign` aan; eerste ondertekende commit vraagt eenmalig de wachtwoordzin in een dialoog (23-11-2026). Oorspronkelijk:: `git config --global user.name/user.email`, `gpg.format ssh`
- [x] gitleaks als pre-commit hook tegen gelekte API-sleutels (S) — globale hook `~/.config/git/hooks/pre-commit` (core.hooksPath in tba.gitconfig), schakelt het lokale `.git/hooks/pre-commit` door; eenmalig overslaan: `SKIP_GITLEAKS=1 git commit` (23-11-2026)
- [ ] Secure Boot weer aan + TPM2 met pincode voor LUKS (L — voorbereid 23-11-2026: LUKS-header op Ventoy-USB (checksum gecontroleerd), back-up initrd/crypttab, `tba-zorin-boot` 1.1.0-2 (dracut-compatibel), scripts in `system/dracut/` (README); nog niet uitgevoerd; `~/luks-header.img` nog niet geshred). Oorspronkelijk: (L; geavanceerd, eerst LUKS-header back-up)

### Branding en uiterlijk
- [x] ★ **GRUB-thema in Pulse-stijl** (M): HUD-hoeken, schild en rode selectiebalk, passend bij het nieuwe opstartscherm — `/boot/grub/tba-void-pulse`, generator `system/grub/build-theme.py`; terug: `sudo rm /etc/default/grub.d/95-tba-pulse.cfg && sudo update-grub` (19-11-2026)
- [x] ★ **Kitty als terminal** (M): er staat al `kitty-void-black.conf` klaar; GPU-rendering en het echte logo als afbeelding in de banner i.p.v. tekenblokjes — standaardterminal; config `~/.config/kitty/kitty.conf`; banner toont het echte logo in kitty (19-11-2026)
- [x] JetBrains Mono **Nerd Font** (S): iconen in `ll`, Starship en btop — iconen in `ll`, Starship, lazygit; ook in GNOME Terminal en VS Code-terminal (19-11-2026)
- [x] Systeemmonitor-widget op het bureaublad in TBA-stijl (M): GNOME-extensie Astra Monitor in rood of Conky-HUD — Astra Monitor in de taakbalk, TBA-kleuren (`dconf/astra-monitor.ini`); actief na opnieuw inloggen (19-11-2026)
- [x] Wallpaper die meeloopt met de dag (S): dynamische XML-diavoorstelling van de Void-varianten — `tba wallpaper day` (nacht/ochtend/dag/avond van Void Black); terug: `tba wallpaper static` (19-11-2026)
- [x] **Presentatiemodus** (M): één commando (`tba present`) dat voor schermdelen bij klanten naar een neutraal thema wisselt, en terug — `tba present on|off` (19-11-2026)
- [x] tmux of zellij met TBA-statusbalk (M) — tmux, `~/.config/tmux/tmux.conf`; prefix + r herlaadt (23-11-2026)
- [x] SSH-login-banner (motd) met dezelfde stijl als de terminalbanner (S) — `/etc/update-motd.d/05-tba` via `sudo system/motd/install.sh`; openssh-server staat niet geïnstalleerd, dus pas zichtbaar na installatie van sshd (23-11-2026)

### Workflow en tools
- [x] atuin (S): versleutelde, doorzoekbare shellgeschiedenis, ook tussen apparaten — Ctrl+R; sync uit tot `atuin register` (19-11-2026)
- [x] lazygit en yazi (bestandsbeheer in de terminal) met TBA-kleuren (S) — `lg` en `y` (19-11-2026)
- [x] direnv + mise (M): per project de juiste Node/Python-versie en env-variabelen — hooks in shell.bash (19-11-2026)
- [x] Open WebUI in Docker als lokale chat bovenop Ollama, met TBA-CSS (M) — `tba webui` → http://localhost:3000, data in volume `open-webui` (19-11-2026)
- [x] Espanso (S): tekstuitbreiding voor vaste agency-teksten, handtekeningen en e-mailsjablonen — `~/.config/espanso/match/tba.yml`; Alt+Spatie = zoeken. TODO: echte teksten invullen (19-11-2026)
- [x] `gh` (GitHub CLI) en inloggen (S) — geïnstalleerd; nog inloggen: `gh auth login` (19-11-2026)

### Onderhoud en schaal
- [x] ★ **Alles in één repo** (M): banner, shell.bash, themes, `tba` en dit plan in git (`tba-dotfiles`) met install-script, zodat een nieuwe laptop in één commando gelijk is — `~/tba-dotfiles` (README). Nog geen remote (19-11-2026)
- [x] De gebruikerslaag opnemen in `tba-zorin-assets` 1.2 (L): systeembreed en via het pakket bij te werken — als apart pakket `tba-os-desktop` 1.2.0 (bron van assets ontbreekt; 1.1.0 herbouwd met dpkg-repack in `dist/`) (19-11-2026)
- [x] Wekelijkse `tba update` via een systemd-timer met melding (S) — `tba-update-check.timer`, maandag 09:30, melding met knop (19-11-2026)
- [x] Eigen TBA // OS-ISO voor teamlaptops met Cubic (L): alle tba-pakketten + instellingen vooraf — voorbereid: `docs/iso.md` + `packaging/iso-chroot.sh`; zelf doorlopen in Cubic (19-11-2026)
