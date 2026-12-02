# THE BLACK AGENCY — brand system

## Identity and visual direction

The desktop collection develops the supplied archive's black-and-red identity into a consistent environment for daily work. The skull-and-shield and hooded-mask references establish the visual character: dark surfaces, precise geometry, restrained illumination and a clearly recognisable emblem. The collection combines cinematic backgrounds with simpler interface assets that remain readable at desktop scale.

**THE BLACK AGENCY** is the canonical name for all new material. Some historical references use **THE DARK AGENCY**; their original files remain unchanged as provenance. They are not evidence that the new desktop should use the older name. The source inventory identifies the input references; new companion assets have their own provenance notes.

The new editable SVG skull-and-shield is a **companion mark**, not an exact vector trace or a replacement for the supplied original. Its reduced detail suits menu icons, avatars, terminal branding and small interface surfaces. Use the original artwork when its specific design is required; use the companion when legibility at reduced size matters.

## Colour system

| Role | Redline | Signal Cyan | Blackout |
| --- | --- | --- | --- |
| Accent | `#FF1744` | `#27F3FF` | `#C1C7D0` |
| Canvas | `#050608` | `#050608` | `#050608` |
| Surface | `#121317` | `#121317` | `#121317` |
| Primary text | `#E5E7EB` | `#E5E7EB` | `#E5E7EB` |
| Intended character | Signature red, focused energy | Cool light, technical clarity | Muted metal, quiet contrast |

Treat these hexadecimal values as the interface design tokens. Cinematic image lighting can introduce related shades; a raster highlight is not a replacement token. Use accents for selection, focus and a limited number of identity details. Keep body text neutral. State meaning must also be expressed through labels or symbols, so red branding does not make every control look like an error.

## Composition and typography

Keep the left side of a desktop wallpaper relatively quiet for icons and open windows. Preserve usable space near the bottom for a dock or panel, and avoid placing essential lettering against screen edges. Detailed artwork should have room to breathe instead of repeating the emblem across every surface.

Use the emblem without its wordmark below 64 pixels. Leave clear space of at least one eighth of its width around it. Place light wordmarks on dark surfaces, preserve their proportions, and check visibility after scaling. The SVG lettering remains editable; DejaVu Sans and Liberation Sans provide practical local font choices. The package does not depend on a proprietary display font.

## Interface consistency

The coordinated icon themes extend existing desktop coverage through `Adwaita,hicolor` inheritance. An application without a custom TBA icon is expected to retain an inherited icon. Do not substitute an unrelated TBA emblem for every missing application: recognition matters more than uniform decoration. The theme metadata follows the [Freedesktop icon-theme model](https://specifications.freedesktop.org/icon-theme/latest/).

GTK 3, shell, terminal and sound treatments are separate optional layers. Keep the same accent across the layers you enable, while allowing modern applications to retain supported native styling. Cosmetic identity does not assert encryption, hardening, security certification, government affiliation or Zorin endorsement. Labels should describe actual functions and measured states.
