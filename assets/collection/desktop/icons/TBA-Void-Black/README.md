# TBA-Void-Black

Newly authored TBA companion icons. Standard desktop names are provided as
independent copies, so ZIP extraction does not depend on symbolic links.
Applications with no matching icon inherit their standard Adwaita/hicolor icon.
Third-party app names identify aliases only; their official logos are not
reproduced. SVG files are scalable from 16 to 512 px.

The optional cursor set in `cursors/` uses the same profile accent and contains
24, 32, 48 and 64 px raster representations in each Xcursor file; `wait` is animated. Cursor source SVGs
are in `cursor-source/`. Activation is manual; default installation does not
change the pointer. On GNOME, select `TBA-Void-Black` as the cursor theme using a
compatible appearance tool, or inspect your current value and use:

```sh
gsettings get org.gnome.desktop.interface cursor-theme
gsettings set org.gnome.desktop.interface cursor-theme 'TBA-Void-Black'
```

Record the first command's value to restore it. Cursor activation and Wayland
application consistency require validation on your actual desktop. Wait and
progress indicators are deliberately static; no animation is claimed.
