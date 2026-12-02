# Afhandeling bronaudit

De ID’s komen uit `20261118-TBA-Zorin-Source-Analysis.md`. De actuele beeld- en installatietests staan in de testmatrix van de kandidaat. In het statusveld beschrijft PASS de expliciet genoemde controle.

| Audit-ID | Status | Bewijs of resterend werk |
| --- | --- | --- |
| H1 | BLOCKED | Op de fysieke USB staat Ubuntu-installatiemedia. Ventoy en release-readback wachten op veiligstellen van de oude gegevens en lokale toegang. |
| H2 | PASS | Manifest met tegen uitwijkende paden begrensde desktopbestanden. Tijdelijke 5 GiB-fixtures, symlink- en hersteltests slagen. |
| H3 | PASS | De entry points in de releasecheckout werken vanaf een andere map, inclusief spaties en apostrof in het pakketpad. Het oude stagingpad bevat nog de historische wrappers. |
| H4 | PASS | Nieuwe bundels selecteren expliciete releasepaden. Supportgegevens, ruwe artworkmappen, VM-disks en USB-backup vallen buiten de distributie. |
| M1 | PASS | Besluit vastgelegd voor Zorin 17.3 Pro. Zorin publiceert ondersteuning tot 1 juni 2027. [Zorin OS details](https://zorin.com/os/details/) |
| M2 | PASS | 4K-vectorbestanden zijn de standaard voor alle vier de profielen. De drie eerder geleverde cinematic-bestanden zijn optioneel. |
| M3 | PASS | De Redline-tussenimage bereikt de live-installer in BIOS. Void Black heeft actuele BIOS-, UEFI- en Secure Boot-liveproeven, installaties en doelimage-schema’s. Bewijs per hash staat in de testmatrix. |
| M4 | PASS | USB-mass-storage op fysieke USB-verbinding met gemelde snelheid 480 Mbit/s. Schrijfsnelheid nog niet gemeten. |
| M5 | PASS | Redline bereikte de live-omgeving met `mokutil --sb-state` op `SecureBoot enabled`. Zie aparte testmatrix voor Void Black en Ventoy. |
| M6 | PASS | Gecontroleerd met `casper/filesystem.size` uit de basisimage. Een proef met 40 GiB raakte vol. Zorin vermeldt 45 GB als minimum voor Pro. Herhalingen gebruiken 64 GiB. |
| M7 | BLOCKED | De laatste backupvergelijking meldt 349 kopieën en 215 toegangsfouten. De concrete ontbrekende gegevens moeten worden veiliggesteld of expliciet vrijgegeven. |
| L1 | PASS | De nieuwe distributie kiest één preview en een beperkt documentmanifest. Historische duplicaten zijn beschikbaar in de stagingmap. |
| L2 | PASS | De desktop-README beschrijft vier profielen en de sectie voor de kandidaat maakt de ISO-route expliciet. |
| L3 | PASS | Alle 39 bronhashes aangetroffen bij 45 bestanden. Vijf extra hashes en één duplicaatgroep. Lokaal detail in `evidence/source-inventory-check.json`. |
| L4 | PASS | Zes hernieuwde PCM-bestanden pieken tussen −18,5 en −12,3 dBFS zonder clipping. Auditie op de HP blijft open. |
| L5 | PASS | `--cursor` neemt de voorkeur op in het hersteljournaal. ISO-default gecontroleerd met Zorins eigen GSettings. |
| L6 | NOT RUN | De native layoutwissel is in GNOME Shell 43.9 waargenomen. Lifecycle en volledigheid van het optionele Shell-CSS-profiel zijn nog niet getoetst. |
| L7 | PASS | Nieuwe ZIP sluit interne Atlas-notities uit. Maintainer gebruikt een lokale placeholder `tba@localhost`. |
| L8 | PASS | Beschikbare tools daadwerkelijk uitgevoerd. Voor rasterexports gebruikt deze build `rsvg-convert`. De guest gebruikt Ubuntu Jammy xorriso en squashfs-tools. |
| L9 | PASS | Git-baseline en wijzigingen vastgelegd in een aparte lokale checkout. Lege historische stagingmappen zijn behouden. |
| 8.5-1 | NOT RUN | Volledige lokale modelresolutie ontbreekt in de experimentele starter. |
| 8.5-2 | PASS | Experimentele starter heeft alleen tijd en SHA-256 van één expliciet gekozen tijdelijk bestand. Een generieke move-actie valt buiten de starter. |
| 8.5-3 | PASS | Bubblewrap voerde de checksum uit tegen een expliciet read-only bestand in een geïsoleerde namespace op de voorbereidingshost. |
| 8.5-4 | NOT RUN | Geen muterende tool in de starter. Het catalogusupdatejournaal heeft onafhankelijke fixturetests. |
| 8.5-5 | PASS | Versie 2025-06-18 met initialize, capabilities, initialized, tools/list en tools/call getest via stdio. |
| 8.5-6 | NOT RUN | De GNOME 43-add-on gebruikt de bestaande ModalDialog. Doelimage-runtimecontrole blijft open. |
| 8.5-7 | NOT RUN | De port gebruikt asynchrone Gio-I/O, tijdslimiet en annulering. Shell-lifecycle moet in de doelimage worden getoetst. |
| 8.5-8 | NOT RUN | De GNOME 43-port registreert een aanpasbare, standaard ongebonden sneltoets en een paneelknop. Gasttest staat open. |
| 8.5-9 | NOT RUN | De starter heeft geen automatisch actieve systemd-user-service. Gastbeleid is niet getoetst met de starter. |
| 8.5-10 | PASS | Expliciete bestandskeuze en `XDG_RUNTIME_DIR`. De tijdelijke symlinkfixture faalde gesloten. |
| 8.5-11 | PASS | Add-on en starter gebruiken TBA-namen. |
| 8.5-12 | PASS | De starter gebruikt Bubblewrap met read-only bindings. Er wordt geen specifiek hostbestandssysteem of eBPF-service verondersteld. |
