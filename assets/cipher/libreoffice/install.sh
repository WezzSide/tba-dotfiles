#!/usr/bin/env bash
# TBA // Cipher voor LibreOffice: installeren of terugdraaien (alleen gebruikersniveau).
#   ./install.sh            installeer of vervang de extensie TBA-Cipher.oxt
#   ./install.sh --revert   verwijder de extensie weer
#   ./install.sh --check    toon alleen status en ontbrekende fonts
set -euo pipefail
ID="agency.theblack.cipher.libreoffice"
HERE="$(cd "$(dirname "$0")" && pwd)"
OXT="$HERE/TBA-Cipher.oxt"
# Lege standaardsjablonen voor nieuwe documenten (Defaults.xcu in de extensie wijst hierheen)
DEFDIR="${XDG_CONFIG_HOME:-$HOME/.config}/libreoffice/4/user/config/tba-cipher"

command -v unopkg >/dev/null || { echo "unopkg niet gevonden (installeer libreoffice-core)"; exit 1; }

fonts() {
  local miss=0 have
  have="$(fc-list : family 2>/dev/null || true)"
  for f in "Chakra Petch" "Liberation Sans" "Iosevka Nerd Font Mono"; do
    if printf '%s\n' "$have" | grep -i "^$f\(,\|$\)" >/dev/null; then echo "  font ok      $f"; else echo "  font MIST    $f"; miss=1; fi
  done
  [ $miss = 0 ] || echo "  (ontbrekende fonts worden door LibreOffice vervangen; PDF's zien er dan anders uit)"
}

running() { pgrep -x soffice.bin >/dev/null 2>&1; }

case "${1:-}" in
  --check)
    list="$(unopkg list 2>/dev/null || true)"
    case "$list" in *"$ID"*) echo "extensie: geinstalleerd" ;; *) echo "extensie: niet geinstalleerd" ;; esac
    [ -f "$DEFDIR/TBA Cipher - Document.ott" ] && echo "standaardsjablonen: aanwezig" || echo "standaardsjablonen: ontbreken"
    fonts; exit 0 ;;
  --revert)
    running && { echo "Sluit eerst LibreOffice (soffice.bin draait)."; exit 1; }
    unopkg remove "$ID" && echo "TBA Cipher-extensie verwijderd."
    [ -d "$DEFDIR" ] && rm -f "$DEFDIR"/*.ott "$DEFDIR"/*.ots "$DEFDIR"/*.otp && rmdir "$DEFDIR" 2>/dev/null; exit 0 ;;
  ""|--install) ;;
  *) echo "gebruik: $0 [--check|--revert]"; exit 2 ;;
esac

running && { echo "Sluit eerst LibreOffice (soffice.bin draait)."; exit 1; }
[ -f "$OXT" ] || { echo "TBA-Cipher.oxt ontbreekt naast dit script"; exit 1; }
mkdir -p "$DEFDIR"
cp "$HERE/templates/TBA Cipher - Document.ott" "$HERE/templates/TBA Cipher - Leeg.ots" "$HERE/templates/TBA Cipher - Presentatie start.otp" "$DEFDIR/"
unopkg add --force --suppress-license "$OXT"
echo "TBA Cipher-extensie geinstalleerd."
fonts
cat <<'TXT'
Volgende stappen in LibreOffice:
  Sjablonen   Bestand > Sjablonen beheren > categorie "TBA Cipher"
  Nieuw       Bestand > Nieuw > Tekstdocument of Werkblad start met het TBA-documentsjabloon
  Palet       kleurkiezer > Palet: TBA-Cipher
  App-kleuren Extra > Opties > LibreOffice > Toepassingskleuren > Schema: TBA Cipher
Terugdraaien: ./install.sh --revert
TXT
