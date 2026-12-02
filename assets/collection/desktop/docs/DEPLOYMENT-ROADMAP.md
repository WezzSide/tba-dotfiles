# Deployment roadmap

## Delivery boundary

This release supplies actual custom assets and a reversible user-local installer for an existing licensed Zorin OS 17/18 GNOME installation. It includes editable material and previews for reviewing the design before application. It is not an ISO, operating-system build, licence upgrade or evidence of a completed installation on the user's hardware.

The sequence below moves from package review to target-machine acceptance. The current delivery has not been deployed into a live Zorin desktop, and target visual acceptance remains pending. Refer to `COMPATIBILITY.md`, `INSTALLATION.md` and the validation report for the exact platform assumptions and executed checks.

## Phase 1 — inspect the target and preview the plan

Extract the package and open a terminal in its root directory as the normal desktop user. Run:

```bash
python3 scripts/tba_desktop.py doctor
bash install.sh --profile redline --dry-run
```

Review the detected OS family, GNOME session, available settings and planned destinations. A dry run does not establish that the desktop has been changed or that the theme renders correctly. Resolve a missing desktop session, unavailable required setting or policy lock before applying. Review the gallery and select Redline, Signal Cyan or Blackout according to your preferred contrast.

## Phase 2 — apply the base profile

Apply the selected profile, for example:

```bash
bash install.sh --profile redline
```

The base changes establish the wallpaper, icon theme and available dark preference. Inspect the desktop before adding optional layers. Keep the extracted package available so its status, restore and recovery commands remain convenient. The installed receipt tracks the original baseline; a profile switch retains that baseline.

## Phase 3 — add optional layers individually

Use the matching dry-run command before each optional application. Add `--gtk3`, `--terminal`, `--sounds` or `--shell` to the profile command as required. Applying one optional layer at a time makes its effect easy to assess.

The shell option requires an already installed and enabled User Themes extension. The installer does not fetch or enable it. Repeat optional flags when switching a layer to another profile; omitting a flag leaves a previously selected optional layer as it is. Select the preferred licensed desktop layout separately in Zorin Appearance.

Native GTK 4/libadwaita apps retain their supported dark styling. Some Flatpak and Snap apps carry their own appearance, so uniform styling across every application is not an acceptance requirement. [Zorin theme guidance](https://help.zorin.com/docs/system-software/third-party-themes/)

## Phase 4 — accept the actual desktop

| Area | Acceptance check |
| --- | --- |
| Displays | Inspect normal and high-DPI scaling, multiple monitors, wallpaper framing and dock clearance. |
| Icons | Check menu, dock and Files; missing custom icons must have recognisable inherited alternatives. |
| GTK 3 | Open familiar apps and verify focus, selections, menus, dialogs and disabled controls. |
| Native GTK 4 | Confirm readable native dark widgets without assuming GTK 3 coverage. |
| Sandboxed apps | Check essential Flatpak apps for readable text and usable dialogs. |
| Shell | If enabled, inspect panel, quick settings, overview, notifications and session lock/unlock. |
| Terminal and sound | Verify command readability, existing profile availability and comfortable event volume. |
| Restore | Preview restore, perform it during acceptance, and confirm the earlier appearance returns; later edits should be preserved as reported conflicts. |

Record the OS, desktop versions, selected options and any visible incompatibility. Mark the desktop accepted only after these checks pass on the intended machine.

## Phase 5 — evaluate boot and login integration separately

Boot, Plymouth and GDM work is a separate future integration. Supplied artwork is creative input, not activated boot infrastructure. Any implementation must be specific to the installed release, preserve authentication and recovery, and be tested independently. A future remastered image also requires reviewing its actual included packages and licences; this delivery makes no blanket redistribution claim.
