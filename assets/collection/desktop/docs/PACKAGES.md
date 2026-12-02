# TBA // OS packages

This system has the collection installed as Debian packages. The per-user installer described in
`source-desktop-docs/INSTALLATION.md` (`install.sh`, `scripts/tba_desktop.py`) belongs to the original
collection ZIP and is not part of these packages.

| Package | Installs |
| --- | --- |
| `tba-zorin-assets` | Four GTK, shell, icon and cursor themes, the sound theme, wallpapers and branding under `/usr/share` |
| `tba-zorin-defaults` | Void Black as the default for new `zorin` sessions; every user can still change it |
| `tba-zorin-boot` | Classic Plymouth theme, a GRUB theme copy and the login screen background |
| `tba-os-desktop` | The user layer (shell, terminal and tool themes), the Pulse boot splash and the Pulse GRUB theme |
| `tba-zorin-desktop` | Nothing itself; depends on the four above at one version |

## Switch profile

The four profiles are `TBA-Void-Black`, `TBA-Redline`, `TBA-Signal` and `TBA-Blackout`.

```sh
gsettings set org.gnome.desktop.interface gtk-theme 'TBA-Redline'
gsettings set org.gnome.desktop.interface icon-theme 'TBA-Redline'
gsettings set org.gnome.desktop.interface cursor-theme 'TBA-Redline'
gsettings set org.gnome.shell.extensions.user-theme name 'TBA-Redline'
gsettings set org.gnome.desktop.background picture-uri-dark 'file:///usr/share/backgrounds/tba/redline-vector-4k.png'
```

The shell line needs the User Themes extension. A new shell theme can take a log-out to show fully.
Wallpapers are also listed in Settings, Appearance.

## Go back to stock Zorin

```sh
gsettings reset org.gnome.desktop.interface gtk-theme
gsettings reset org.gnome.desktop.interface icon-theme
gsettings reset org.gnome.desktop.interface cursor-theme
gsettings reset org.gnome.shell.extensions.user-theme name
sudo apt remove tba-zorin-defaults      # then the resets above fall back to Zorin's own defaults
```

`sudo apt remove tba-zorin-desktop tba-os-desktop tba-zorin-boot tba-zorin-defaults tba-zorin-assets`
removes everything. Removing `tba-zorin-boot` or `tba-os-desktop` rebuilds the initramfs and the GRUB menu.
