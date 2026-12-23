# TBA // Defend (1.4)

Blue-team side of TBA OS 1.4, in the direction of Kali Purple. Two layers:

| Layer | What | Where |
|---|---|---|
| A | Light tools on every workstation, menu grouped by NIST CSF 2.0 | this folder, later package `tba-defend-desktop` |
| B | SOC stack: Wazuh manager + dashboard, Suricata/Zeek sensor, Velociraptor | Wes's HP ZBook, via tba-beheertool (tailnet only) |

## Menu (`menu/`)

`python3 defend/menu/build_menu.py` writes the launchers (`applications/`), menu directories, the merged XDG
menu and `bin/tba-defend-run` from the tool list at the top of the script. Every launcher has `TryExec`, so the
menu only lists tools that are installed. Terminal tools open in kitty through `tba-defend-run <id>`.

```bash
tba defend menu --dry-run     # or defend/menu/install-menu.sh
tba defend menu               # launchers, Zorin menu submenu, "TBA // Defend" app-grid folder
tba defend menu --revert      # remove exactly what was added
```

Package: `packaging/build-defend.sh` builds `tba-defend-desktop` (tools, system-wide menu, `tba-defend`).
Not done yet: CyberChef offline, the SOC-stack launchers, the Wazuh agent (needs the ZBook manager).
