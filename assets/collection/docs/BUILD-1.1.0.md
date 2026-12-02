# TBA Zorin 17.3 Pro bouwen

Gebruik de originele Pro-ISO die bij de licentie van de eigenaar hoort. De builder controleert 7.741.827.072 bytes en SHA-256 `de7b8ffe409fca8d3f473b853709f522d42fc45e68d1fd933453bbd72db86396`.

## Bron en pakketten

1. Draai `bash ai/fetch.sh /pad/naar/lege-vendormap` als normale gebruiker voor een nieuwe uitgeverssnapshot. Bewaar de opgehaalde controles, versies en gegenereerde lock. De bijgevoegde lock beschrijft de build van 18 november 2026.
2. Bouw `tba-ai-cli` met `python3 ai/build_cli_deb.py vendor-lock.json /pad/naar/vendormap tba-ai-cli_1.1.0-1_amd64.deb`. Dit script werkt offline.
3. Genereer desktopassets met `python3 desktop/source/build_design_assets.py` en `python3 desktop/source/build_experience.py --wallpapers --gallery`. Gebruik Inkscape of rsvg-convert. `--wordmark WEZZCORE` kan de Void Black-bootvermelding vervangen. Controleer benodigde fonts op de bouwmachine.
4. Maak `desktop/SHA256SUMS` en `desktop/desktop-payload.json` met `python3 desktop/source/release_manifest.py`. Bouw assets vervolgens met `integration/kit-1.1.0/build_assets_deb.py --assets-root desktop --output-dir /lege/pakketmap`.
5. De kit voor deze kandidaat heeft een eigen SHA-256 en een lijst van alle offline pakketnamen, versies en hashes in `release-lock.json`. Defaults en het bootpakket worden met distributiegereedschap tegen de doelimage gebouwd. Controleer een nieuwe kit bij iedere wijziging opnieuw.

## Offline guest

Het voor deze kandidaat gebruikte gastprofiel is QEMU/KVM q35 met twee vCPU’s, circa 2,2 GiB RAM, geen netwerk en een nieuwe virtuele builddisk van 125 GiB. De ISO en kit zijn read-only ingelezen, de VM had toegang tot een aparte uitvoermap. De virtuele schijf is in de guest als ext4 ingericht. Gasttools `xorriso` en `libisoburn1` 1.5.4-2 kwamen via APT-verificatie uit Ubuntu Jammy. De compileertool voor de GDM-resource komt uit Ubuntu Jammy `libglib2.0-dev-bin` 2.72.4-0ubuntu2.11 en is in de kit gehasht. Geen fysieke schijf of USB wordt aan de guest toegewezen.

Start in de guest als administrator, met de betrokken paden aangepast aan de guest:

```sh
python3 owner_build_iso.py --build --project /mnt/work/project \
  --iso /mnt/source/Zorin-OS-17.3-Pro-64-bit.iso \
  --kit-zip /mnt/inputs/20261118-TBA-Zorin-ISO-Integration-1.1.0.zip \
  --release-lock /mnt/inputs/release-lock.json --profile void-black
```

De builder houdt eerdere pogingen in hun eigen mappen. Deze kandidaat hergebruikt de gecontroleerde uitpakfase na de ontbrekende import in de eerste assemblage. De hervatstap verifieert de nieuwe kit en installeert de gecorrigeerde AI-bundel voordat hij een nieuwe SquashFS maakt. Zstd-niveau 3 werd gekozen voor de tweede compressie. De bron behoudt zijn oorspronkelijke compressie. Hij start package-tools in een afzonderlijke netnamespace en toetst de eindtoestand aan echte dpkg- en GSettings-uitvoer. De image behoudt de Zorin-basis, EFI-binaries en kernel. De live-initramfs bouwt voort op de bestaande Casper-archive. De geïnstalleerde initramfs wordt gegenereerd met de in de image aangetroffen kernel. De verouderde SquashFS-signatuur valt weg omdat de bestandssysteeminhoud is veranderd. Dat is een andere integriteitslaag dan UEFI Secure Boot.

`integration/tools/boot_vm.py` ondersteunt BIOS, UEFI en UEFI met eigen Secure Boot-variabelenkopie. Gebruik voor Secure Boot de toestand gemeld door `mokutil --sb-state` in de gast, samen met het VM-commando en de geteste ISO-hash. Gebruik per installatietest een nieuwe virtuele schijf. De testmatrix telt een proef pas als PASS wanneer het beoogde gastscherm, commando of herstel is waargenomen.
