# Terminal profiles

`gnome-terminal-*.json` has this schema: `name`, `foreground`, `background`,
`cursor`, and `palette` (16 ANSI RGB hex colours). It is input for the optional
installer integration, not a file GNOME Terminal imports directly.

Kitty files can be included from an existing `kitty.conf`. Foot INI colour
sections can be copied into an existing profile. Starship TOML files are
optional and require Starship to be installed separately. They use plain text
language labels and avoid a Nerd Font dependency. Preview them with a temporary
`STARSHIP_CONFIG` variable before choosing a permanent configuration. Existing
shell startup files are not touched by this package.

The terminal colour design uses opaque surfaces for predictable contrast.
Bright cyan is deliberately not used for all body text.
