# Theme coverage and boundaries

## GTK 3

Each GTK 3 theme imports the embedded Adwaita dark CSS and overrides the colour,
surface, spacing, focus, and widget treatment. This provides a complete widget
base. The build environment has GTK 3.24; the generated CSS is parser-checked.
Actual Zorin applications still need a visual check after activation. GTK 3
theming is optional in the installer.

## GTK 4 / libadwaita

Themes include GTK 4 palettes and the native Zorin libadwaita opt-in marker.
Select an application theme in Zorin Appearance. Containerized applications
can continue to use their bundled themes. Target-image visual validation is pending.

## GNOME Shell

The shell stylesheet is an **optional, version-sensitive theme prototype**.
It covers common panel, menu, quick-settings, overview, dash, notification,
calendar, and dialog selectors. It has not been exercised in a live Zorin shell.
Use only with an already installed and enabled User Themes extension. Shell
selectors and layout extensions vary with Zorin release. Do not activate the
stylesheet on a workstation you cannot restore from another session.

GDM's system login screen, bootloader, Plymouth, extensions, and Zorin's paid
layouts are not replaced. Use Zorin Appearance to pick an available layout.
