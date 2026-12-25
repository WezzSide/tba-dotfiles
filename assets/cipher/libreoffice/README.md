# TBA // Cipher voor LibreOffice

Versie 1.4.0 · 24 december 2026 · gebouwd uit de Cipher R4-tokens (`foundation/tokens.json`, profielen `paper` en `redline`).

Eén extensie, `TBA-Cipher.oxt`, levert alles: sjablonen, kleurenpalet, een applicatiekleurschema en de TBA-fonts als standaard. Installeren en terugdraaien gaan met `install.sh` en raken alleen het gebruikersprofiel.

```bash
./install.sh            # LibreOffice eerst sluiten
./install.sh --check    # status en fonts
./install.sh --revert   # verwijdert de extensie weer
```

## Wat zit erin

| Onderdeel | Waar in LibreOffice | Stijl |
|---|---|---|
| **Brief** (`.ott`) | Sjablonen › TBA Cipher | Papier. Briefhoofd met merk en afzender, kenmerkblok, voettekst met KvK/BTW/IBAN. Eerste pagina eigen paginastijl *TBA Briefpapier*. |
| **Memo** (`.ott`) | idem | Papier. Kop met Aan/Van/Datum/Classificatie/Actie, kern-callout, vervolgpunten. |
| **Rapport** (`.ott`) | idem | Papier. Omslag (*TBA Omslag*), inhoudsopgave, genummerde koppen `1 // …`, tabel met statuslabels, codeblok. |
| **Rekenblad** (`.ots`) | idem | Liggend A4. Celstijlen TBA Kolomkop, Tekst, Mono, Getal, Valuta, Datum, Procent, Totaal, Status × 5, plus Donker en Donker Kop voor schermdashboards. |
| **Factuur** (`.ots`) | idem | Formules voor regels, subtotaal, btw (per regel) en totaal; vervaldatum = factuurdatum + 14. |
| **Presentatie** (`.otp`) | idem | 16:9. Masters TBA-Titel (seal), TBA-Inhoud, TBA-Sectie (groot nummer) donker in Redline, plus **TBA-Papier** licht voor print. |
| **Palet** `TBA-Cipher.soc` | Elke kleurkiezer › Palet | 39 kleuren: papier- en donkerprofiel, vier accenten, statuskleuren (scherm en papier). |
| **Document** (`.ott`) | Bestand › Nieuw › Tekstdocument | **Het standaard TBA-sjabloon.** Elk nieuw tekstdocument begint hiermee: kop met merk en classificatie, voettekst met titel en paginanummer, titelblok (kenmerk, titel, ondertitel) en alle TBA-stijlen. |
| **Presentatie start** (`.otp`) | Bestand › Nieuw › Presentatie | Standaard voor nieuwe presentaties: titeldia en één inhoudsdia met de TBA-masters. |
| **Leeg** (`.ott`, `.ots`) | Sjablonen › TBA Cipher; Calc: Bestand › Nieuw › Werkblad | Alleen de TBA-stijlen, zonder kop of voettekst. Het lege werkblad is de standaard voor Calc. |
| **Standaardfonts** | Nieuwe lege documenten in Writer, Calc en Impress | Tekst Liberation Sans (was Liberation Serif in Writer), koppen Chakra Petch, vaste breedte Iosevka Nerd Font Mono. Zichtbaar onder Extra › Opties › Writer › Standaardlettertypen. |
| **Kleurschema** *TBA Cipher* | Extra › Opties › LibreOffice › Toepassingskleuren | Donkere werkruimte rond witte pagina's, accentkleur voor pagina-einden en markeringen. |

Writer-stijlen die je in alle drie de documenten terugvindt (F11): Heading 1–4, Title, Subtitle, **TBA Label**, **TBA Callout**, **TBA Code**, **TBA Classificatie**, **TBA Lijn**, **TBA Klein**, tekenstijlen **TBA Mono**, **TBA Accent**, **TBA Tag** en **TBA Status Nominaal/Actief/Goedkeuring/Alarm/Onbekend**, lijststijlen **TBA Opsomming** en **TBA Nummering**.

Klikbare velden tussen `<haken>` zijn plaatshouders: klik en typ. Ze worden niet afgedrukt zolang ze leeg zijn.

**Classificatie** staat één keer in het document als gebruikersveld `Classificatie` (standaard `TBA // INTERN`) en komt terug in kop en metadata. Wijzigen: Invoegen › Veld › Meer velden › Variabelen › Gebruikersveld › *Classificatie*.

## Keuzes

- **Documenten zijn licht (papierprofiel), de presentatie is donker.** Brieven, memo's, rapporten en facturen worden geprint of als PDF verstuurd; het R4-papierprofiel (inkt `#171B20`, accent `#9C1632`) is daarvoor gemaakt. Voor dia's op scherm is Redline donker; de master TBA-Papier is er voor hand-outs.
- **Typografie volgt BR-009:** Chakra Petch voor koppen, Liberation Sans voor tekst, Iosevka Nerd Font Mono voor labels, ID's en getallen.
- **Het merkteken is de core-shield uit R4**, voor papier herkleurd naar inkt en papieraccent. De volledige seal staat alleen op de titeldia.
- **Statuskleuren op papier (ASSUMED):** de schermstatuskleuren zijn op wit onleesbaar, dus de papiervarianten zijn donkere tekst op een lichte tint. Ze staan nog niet in `tokens.json`.
- **Kleurschema laat de paginakleur wit.** Een donkere pagina zou de papiersjablonen onleesbaar maken.

## Standaardfonts

De standaardsjablonen (Document, Presentatie start, Leeg.ots) worden door `install.sh` gekopieerd naar `~/.config/libreoffice/4/user/config/tba-cipher/` en de extensie (`Defaults.xcu`) wijst daarheen. `--revert` verwijdert beide.

De fonts staan in de extensie (`FontsWriter.xcu` en `FontsVCL.xcu`), dus `--revert` zet ook die terug. Heb je zelf ooit in Opties een standaardfont gekozen, dan wint jouw eigen instelling. Zet hem dan onder Extra › Opties › Writer › Standaardlettertypen op *Standaard*. Bestaande documenten veranderen niet.

## Koppen in gewone zin (1.4.0)

Sinds 1.4.0 volgen de koppen het designsystem: Heading 1 tot 3, Title, de inhoudsopgave, de diatitels en *TBA Titel* in Calc staan in gewone zin, zonder hoofdletters en zonder extra letterafstand. Hoofdletters blijven voor de naam van het bureau, labels, classificaties en kenmerken. Bestaande documenten veranderen niet vanzelf: ze houden de stijlen waarmee ze gemaakt zijn.

LibreOffice 24.2 zet gewicht 600 op papier met Chakra Petch Bold, ook als SemiBold is geinstalleerd (gezien in de ingesloten fonts van de PDF's).

## Herbouwen

```bash
cd src
python3 build.py                       # schrijft ../dist
soffice --headless --accept="pipe,name=tba;urp;" &
python3 finalize.py ../dist/templates  # formules, inhoudsopgave, thumbnails (python3 met uno)
python3 build.py --oxt                 # verpakt de extensie opnieuw
```

Alle merkwaarden staan bovenin `build.py`.

## Getest en niet getest

Getest in LibreOffice 24.2 (headless, Linux): alle XML is geldig, de zes sjablonen openen en exporteren naar PDF (zie `preview/`), formules rekenen goed (factuur € 1.754,50), de inhoudsopgave vult zich, en `install.sh` installeert, vervangt, controleert en verwijdert de extensie. Templatepad, paletpad en het kleurschema *TBA Cipher* zijn na installatie via UNO aangetoond.

**Niet getest op de ProBook.** De previews van 1.4.0 zijn gemaakt met de echte fonts (Chakra Petch, Liberation Sans, Iosevka Nerd Font Mono); de weergave van fonts, de Sjablonenbeheerder en het kleurschema op het scherm moet daar nog bekeken worden.

## In deze repo

Gebouwde bestanden (`TBA-Cipher.oxt`, `TBA-Cipher.soc`, `templates/`, `preview/*.png`) zijn meegecommit zoals `generated/` van het desktopthema. Na een wijziging in `src/build.py`: herbouwen volgens de stappen hierboven en `dist/` terugkopiëren naar `templates/` en deze map.
