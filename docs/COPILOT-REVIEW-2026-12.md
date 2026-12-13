# Onafhankelijke review na Claude-update – 13 december 2026

## Doel

Deze wijzigingen blijven op een aparte werkbranch tot Halil ze heeft bekeken. De branch verandert geen
les-ID's, Latijnse progressleutels, opslagvelden of accountformaten.

## Reeds gecontroleerd

- Claude-update `57b7397` is gepulled en vormt het startpunt.
- `bash tests/check.sh` slaagt.
- `node tools/check.js` geeft geen fouten; alleen drie bestaande schrift/uitspraakmeldingen.
- De cursus bevat 133 lessen en 3007 bronitems.
- Alle bestaande les-ID's en Latijnse vormen blijven compatibel.
- Claude heeft geen leerlogica, opslagformaten of accountformaten gewijzigd in commit `57b7397`.

## Reviewbevindingen

### 1. Beschadigde sessies en accounts kunnen niet uniform worden afgehandeld

`users()` faalt veilig bij een corrupt accountsbestand, maar `SESS_F` wordt via `load_json` overal als
een dictionary gelezen zonder geldig formaat te controleren. Een corrupt of fout type sessiebestand kan
een login- of logoutverzoek laten crashen.

**Voorgestelde reparatie:** hergebruik een kleine, veilige JSON-load met dictionarycontrole voor
sessies. Beschadigde sessies behandelen als leeg, niet als automatische toegang.

### 2. Login heeft nog geen noemenswaardige misbruikbeperking

De login houdt een vaste vertraging van 1,5 seconde aan, maar meerdere IP-adressen kunnen veel pogingen
parallel blijven proberen. Dit is alleen een beveiligingsrisico op een app die via LAN/Tailscale is
bereikbaar; extern verkeer wordt vooral niet aanbevolen.

**Voorgestelde reparatie:** een eenvoudige proceslokale limiet per IP en per accountnaam, met korte
blokkade na opeenvolgende fouten. Geen externe service of wijziging aan accountdata.

### 3. Voortgangsobjecten mogen niet elk geldige JSON-type zijn

`PUT /api/progress/{user}` controleert geldige JSON en een maximale grootte van 5 MB, maar accepteert
bijvoorbeeld arrays of een string als topniveau. De browser verwacht vervolgens een object.

**Voorgestelde reparatie:** topniveau moet een JSON-object zijn; anders antwoordt de API met 400.

### 4. Feedbackupdate verdient een browserfouttest

De zichtbare animaties respecteren `prefers-reduced-motion`, en confetti gebruikt geen vaste documentpositie.
De code moet nog apart worden getest in een echte browser met:
- opties, bouwzin en typevraag;
- geluidsweergave na een accountlogin;
- `prefers-reduced-motion: reduce`;
- mobiele trilling zonder Web API.

## Bewuste keuzes die niet worden gewijzigd

- Geen les-ID's of Latijnse vormen wijzigen.
- Geen `S.srs`, `S.done`, `S.days`, `S.mine` of `K` wijzigen.
- Geen accounts, wachtwoordhashes of sessie-cookieformat wijzigen.
- Geen nieuwe externe provider toevoegen.
- Geen betaalde TTS inschakelen.

## Aanwezige controles

- Python: `python3 -m compileall app/server.py tools/*.py`
- Cursus: `node tools/check.js`
- Lokale suite: `bash tests/check.sh`
- Echte server: start met een tijdelijke `DATA_DIR` en draai login-, sessie- en progresscases via TestClient.

## Geplande en uitgevoerde veilige fixes

1. `SESS_F` wordt uitsluitend als dictionary gebruikt; corrupt of verkeerd getypeerde sessiegegevens worden
   als geen sessie behandeld.
2. `PUT /api/progress/{user}` weigert JSON-arrays en strings als topniveau.
3. Loginpogingen krijgen een proceslokale limiet: na vijf mislukte pogingen voor dezelfde naam/IP volgt
   tien minuten blokkade. Dit wijzigt accountdata en sessieformaten niet.
4. De fixes krijgen een kleine servertest in `tests/test_server.py`.
5. De drie HTML-pagina's krijgen een inline SVG-favicon; browser `404 /favicon.ico` wordt voorkomen.

## Huidige status

- Nog niet gedeployed.
- Browser smoke-check uitgevoerd: app en `/api/config` reageren lokaal.
- De serverfixes staan op de aparte branch `review/copilot-post-claude`.
- `tests/check.sh`, `node tools/check.js` en de serverunittests moeten op deze branch slagen.
- Halil en Claude kunnen daarna de branch-diff en dit document inspecteren voordat gemerged wordt.
