# AI-tools in TBA

Het pakket `tba-ai-cli` levert `codex`, `claude` en `gemini` via `/usr/bin`. Gemini gebruikt een private Node.js-runtime. Het image laat gebruikers inloggen via elk programma. Er worden geen accounts of sleutels meegeleverd. Modelgebruik vereist doorgaans netwerk. De CPU-modellen in de catalogus vereisen een eigen lokale runtime.

De CLI-bundel is vastgezet in [vendor-lock.json](../ai/vendor-lock.json). GitHub-releasegegevens leveren de uitgevershash van Codex en de Gemini-bundel. Voor Claude is ook de manifesthandtekening tegen de vastgezette Anthropic-sleutel gecontroleerd. Node is getoetst aan de gepubliceerde SHA-256-lijst. De verifieer- en bouwscripts halen niets op tijdens het bouwen. Zie [Codex](https://github.com/openai/codex), [Claude Code](https://code.claude.com/docs/en/setup#verify-the-manifest-signature), [Gemini CLI](https://geminicli.com/docs/reference/configuration/) en [Node.js](https://nodejs.org/en/about/previous-releases).

Vervang de systeemversies met een nieuw gecontroleerd Debian-pakket. Codex slaat de updatecontrole bij opstarten over. Claude gebruikt de gedocumenteerde `DISABLE_AUTOUPDATER`-variabele. Gemini leest `general.enableAutoUpdate=false` uit het door dpkg beheerde systeembestand `/etc/gemini-cli/settings.json`. Dit beperkt alleen de automatische update. Gebruikers behouden hun eigen inloggegevens en andere voorkeuren.

Open **TBA AI Tools** in het toepassingsmenu of gebruik het terminalcommando:

```sh
tba-ai list
tba-ai doctor
tba-ai install uv
tba-ai update uv
tba-ai remove uv
```

Downloads en bestanden van optionele gebruikerscomponenten komen onder `${XDG_DATA_HOME:-$HOME/.local/share}/tba-ai/components/<id>`. De uitvoerbare bestanden staan in de componentmap. APT-opties vragen via polkit om toestemming en gebruiken bestaande ondertekende bronnen. Lokale modelbestanden worden pas opgehaald nadat een optie is gekozen.

Open **Diagnostics** in de catalogus om de geïnstalleerde versies, de vrije schijfruimte, het beschikbare RAM en eventuele ontbrekende afhankelijkheden te bekijken. Gebruik **Export…** om het rapport als tekstbestand op te slaan. `tba-ai doctor` geeft dezelfde gegevens als JSON. De diagnose controleert de versie van de meegeleverde CLI’s en gebruikt daarvoor een lege gebruikersconfiguratie. Het rapport bevat geen accountgegevens, inlogstatus, omgevingsvariabelen of persoonlijke paden.

Gebruik **Cancel download** om een download van de catalogus te stoppen. Een eerder geïnstalleerde versie blijft bruikbaar. Herhaal de actie vanuit de catalogus om opnieuw te downloaden. APT beheert zelf de installatie van pakketten waarvoor polkit om toestemming vraagt.

De eerste-startdialoog kan worden gesloten en wordt per gebruiker één keer aangeboden. De catalogus vermeldt per module waarom de runtime, de editoroptie en de volledige Omnibar nog niet beschikbaar zijn.
