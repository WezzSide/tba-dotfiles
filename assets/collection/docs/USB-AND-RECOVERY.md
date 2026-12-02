# Installatie-USB en herstel

## USB

De bedoelde schijf is een verwijderbare **ProductCode** met serienummer `1625021241337397078`, transport USB en capaciteit `62914560000` bytes. De lokale device-naam kan na opnieuw aansluiten veranderen. Controleer de identiteit opnieuw met:

```sh
lsblk -b -o NAME,TYPE,SIZE,TRAN,RM,MODEL,SERIAL,FSTYPE,LABEL,MOUNTPOINTS -e 7
```

Deze stick was nog Ubuntu-installatiemedia. De hercontrole bevestigde 289 bestandshashes en 60 symlinkdoelen in de bestaande backup. Op de alleen-lezen en zonder journalreplay aangekoppelde ext4-partitie gaven dezelfde 215 items toegangsfouten. De partitie is daarna afgekoppeld. Stel de nog ontbrekende gegevens veilig via de bevoegde lokale eigenaar voordat de stick wordt geformatteerd.

Ventoy kan het bootmenu voor de ISO en het bestandssysteem voor de overige releasebestanden op dezelfde stick leveren. Een gewone kopie van de ISO op de oude Ubuntu-media maakt geen TBA-installatiestick. Controleer vóór het formatteren model, serienummer, capaciteit en transport, en weiger bij meerdere kandidaten of bij een interne systeemschijf. Hergebruik een bestaande gezonde Ventoy-partitie als die later is ingericht. Gebruik een bestandssysteem dat ISO-bestanden van meer dan 4 GiB ondersteunt. [Ventoy-documentatie](https://www.ventoy.net/en/doc_start.html)

Na een geautoriseerde overdracht toetst `sha256sum -c SHA256SUMS` de releasebestanden vanaf de USB. Doe dit na het leegschrijven van buffers en liefst opnieuw na aansluiten. Registreer het fysieke HP-bootresultaat apart. Start op de HP via het eenmalige bootmenu. De eigenaar kiest of Zorin slechts wordt geprobeerd of op de interne schijf wordt geïnstalleerd. De eigenaar kiest ook een eventueel nieuw encryptiewachtwoord.

## Herstel op een geïnstalleerde testmachine

- Gebruik de GRUB-menuoptie voor geavanceerd opstarten als je een eerder geïnstalleerde kernel of recovery moet kiezen.
- Het bootpakket registreert Plymouth en de GDM-resource via alternatives. Verwijderen met `sudo apt remove tba-zorin-boot` verwijdert de TBA-alternatieven, herstelt het omgeleide slideshow-bestand en activeert de update van de initramfs. Controleer na een verwijdertest beide alternatives en start opnieuw op.
- Gebruik na een kernelwijziging de actieve imageversies voor regeneratie. Voor herstel op een geïnstalleerd systeem zijn `sudo update-initramfs -u -k all` en `sudo update-grub` de distributiegereedschappen. Bewaar per kernversie herstelbewijs.
- Voor een per-user installatie uit de Desktop ZIP gebruik je `bash uninstall.sh --dry-run` voor het hersteloverzicht en `bash uninstall.sh` voor het herstel. Het journaal houdt latere wijzigingen apart en meldt conflicten.
