#!/usr/bin/env bash
# Stage 2 (after stage 1 booted fine AND Secure Boot is on): unlock LUKS with TPM2 + PIN.
# Interactive: asks for the current LUKS passphrase and a new PIN. The passphrase keyslot stays as recovery.
set -euo pipefail
[[ $EUID -eq 0 ]] || { echo "run with sudo" >&2; exit 1; }
DEV=/dev/nvme0n1p3
mokutil --sb-state | grep -q "SecureBoot enabled" || { echo "Secure Boot is not enabled; enable it in the BIOS first (PCR 7 changes when it is toggled)." >&2; exit 1; }
command -v dracut >/dev/null || { echo "run stage 1 first" >&2; exit 1; }
cp -p /etc/crypttab /etc/crypttab.voor-tpm
systemd-cryptenroll --tpm2-device=auto --tpm2-pcrs=7 --tpm2-with-pin=yes "$DEV"
grep -q 'tpm2-device' /etc/crypttab || sed -i -E '/^nvme0n1p3_crypt /s/(luks[^ ]*)$/\1,tpm2-device=auto/' /etc/crypttab
grep nvme0n1p3_crypt /etc/crypttab
dracut --force --kver "$(uname -r)"
echo "Reboot: you should get a PIN prompt. Wrong PIN or no TPM: fall back to the passphrase."
echo "Undo: systemd-cryptenroll --wipe-slot=tpm2 $DEV ; cp /etc/crypttab.voor-tpm /etc/crypttab ; dracut --force"
