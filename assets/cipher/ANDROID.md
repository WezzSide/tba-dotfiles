# TBA // Cipher on Android (Pixel 10 Pro)

Same tokens, seal and icon tile as the desktop. Built for a stock, unrooted Pixel 10 Pro
(6.3", 1280 x 2856, shipped with Android 16). Nothing here needs root.

## What you get (`generated/android/`)

| Path | What |
|---|---|
| `wallpapers/<palette>/cipher-<palette>-home-1280x2856.png` | Home: seal + cipher rings in the band between At a Glance and the icons |
| `wallpapers/<palette>/cipher-<palette>-lock-1280x2856.png` | Lock: small mark low, so the big Pixel clock and notifications stay clear |
| `apk/tba-cipher-icons-<palette>.apk` | Icon pack (23 icons) for Lawnchair or any launcher that takes ADW/Nova icon packs |
| `icons/<palette>/png/*-432.png`, `*.svg` | Same icons as plain images, for a launcher that lets you pick an icon from a file |
| `preview/phone-<palette>.png`, `preview/icons-redline.png` | Mock-ups (not screenshots) |
| `COMPONENTS.md` | Which app each icon is applied to automatically |

Icons: phone, messages, secure-chat, browser, camera, photos, mail, maps, settings, store, clock, calendar,
contacts, files, calculator, obsidian, terminal, claude, mesh (Tailscale), music, video, authenticator,
wallet. Each glyph is an original TBA drawing of what the app does, not the app's own logo.

## Why a launcher

Pixel Launcher still cannot load icon packs (Android 16, checked 2026-12-10); its only custom icons are
Google's AI-generated styles. So the icons need a third-party launcher. Default choice: **Lawnchair 15**
(open source, Pixel-Launcher look, icon packs, square icon shape). Wallpapers and colours work on the stock
launcher too, so you can stop after step 2.

## Install

1. **Get the files on the phone.** Taildrop from the ProBook (`tailscale file cp <files> <phone>:`), USB, or Drive.
2. **Wallpapers and colours** (stock Pixel, no launcher needed):
   - Files app, open `cipher-redline-lock-1280x2856.png`, Set as wallpaper, Lock screen. Then the `home` one, Home screen.
     The images are native size: if the phone offers zoom or crop, keep it at full fit.
   - Settings, Wallpaper & style: Dark theme on. Colours: pick the red option under Wallpaper colours,
     or Basic colours red. Themed icons off (it would repaint the TBA icons).
   - Lock screen clock: pick a thin digital style; the accent colour follows the colour choice above.
3. **Launcher:** install Lawnchair 15 (GitHub releases or Obtainium; the Play Store build is older). Settings,
   Apps, Default apps, Home app, Lawnchair.
4. **Icon pack:** allow your Files app to install unknown apps, open `tba-cipher-icons-redline.apk`, Install.
   It has no app icon of its own. Lawnchair: Settings, General, Icon pack, *TBA Cipher Icons (Redline)*.
   Icon shape: Square (the tile has its own frame and corner brackets; a round mask cuts them off).
   Themed icons off.
5. **Apps without a TBA icon** keep their own icon. Long-press, Edit (pencil), tap the icon, and pick from the
   TBA pack by hand. That also fixes any app whose row in `COMPONENTS.md` is marked `?`.
6. Optional: Lawnchair, Settings, General, Font, Chakra Petch (if your Lawnchair build offers Google Fonts).
   The system font on a stock Pixel cannot be changed without root.

**Revert:** Default apps, Home app, Pixel Launcher; uninstall *TBA Cipher Icons*; pick your old wallpaper in
Wallpaper & style.

## Rebuild

```bash
python3 assets/cipher/build.py         # tokens -> desktop (also needed by android.py)
python3 assets/cipher/icons.py
python3 assets/cipher/android.py       # wallpapers, icons, previews, iconpack/ res tree
assets/cipher/android-iconpack.sh      # APKs; needs aapt zipalign apksigner keytool + android.jar
```

The signing key lives outside the repo (`~/.local/share/tba/android-iconpack.jks`, override with
`TBA_ANDROID_KEYSTORE`). Android only accepts an update signed with the same key; a new key means
uninstall first. Bump `VERSION_CODE` for every update.

## Not verified

- Not tried on a real Pixel 10 Pro: no device here. Wallpaper placement is judged from the Pixel layout,
  and the APK was checked with `aapt dump` and `apksigner verify` only.
- Component names marked `?` in `COMPONENTS.md` (Claude, Obsidian, Termux, Tailscale, Signal, WhatsApp,
  Telegram, Firefox, music, YouTube, Authenticator, Wallet, Files) are from memory. Step 5 covers misses.
- Which red Material You picks from the wallpaper depends on the phone's colour extraction.
