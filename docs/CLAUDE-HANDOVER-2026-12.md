# Darija Daily – onafhankelijke review en overdracht

**Datum:** 13 december 2026
**Werkbranch:** `review/improvements-dec-2026`
**Status:** wijzigingen staan op een aparte branch; `main` is niet rechtstreeks aangepast. Zie sectie 10 voor aanpassingen na de tweede review.

## Samenvatting

De wijzigingen richten zich op drie prioriteiten: meer actief ophalen uit het geheugen, een eenvoudige kindmodus en een aantal serverbeveiligings-/betrouwbaarheidsproblemen. Bestaande les-ID's, bestaande Latijnse vormen en de vorm van de voortgangs-JSON zijn behouden.

## 1. Actiever ophalen uit het geheugen

**Bestand:** `app/web/index.html`

- In de tweede fase van een normale lesronde is de eerste vraag nu gegarandeerd een typevraag: de Nederlandse betekenis verschijnt en de leerling typt zelf de Darija-vorm in Latijnse letters.
- De overige items houden de bestaande variatie van meerkeuze, zinsbouw en luisteren.
- In dagelijkse herhaling is type-invoer ook een mogelijke vraagvorm.
- De bestaande normalisatie blijft hoofdletters, spaties en leestekens mild behandelen; 3, 7 en 9 blijven betekenisvolle klanken.
- De bestaande spacing, fout-terugkomregel, interleaving en SRS-velden zijn niet vervangen.

**Waarom:** Rowland (2014) bundelde experimenteel onderzoek naar testen versus opnieuw bestuderen. De meta-analyse vond dat ophalen uit het geheugen doorgaans meer retentievoordeel geeft dan opnieuw bestuderen; recall-vragen kunnen meer voordeel opleveren dan herkenningsvragen. Daarom is niet elke vraag moeilijker gemaakt: één gegarandeerde vrije ophaalvraag per lesronde is een kleine, haalbare eerste stap.

Bron: https://doi.org/10.1037/a0037559

## 2. Kindmodus

**Bestand:** `app/web/index.html`

Open de cursus met `?kind=1`, bijvoorbeeld `http://<server>:8095/?kind=1`.

De kindmodus:
- toont alleen niveaus 1 t/m 3;
- toont een eenvoudiger startscherm met één volgende les en één knop voor herhaling;
- gebruikt rondes van maximaal vijf nieuwe items en maximaal twee oude items;
- kiest vooral plaatjes, luisteren en eenvoudige herkenning; geen typevragen of zinsbouw met tegels;
- verbergt de vrije AI-chat en 'Mijn woorden';
- filtert herhaling en de zichtbare aantallen op de eerste drie niveaus.

De modus gebruikt bewust dezelfde bestaande account- en voortgangsstructuur. Het is dus geen apart kinderaccount of volledige ouderlijke beveiliging. Maak aparte accounts als kinderen hun eigen voortgang nodig hebben. De kindmodus is een beperkte leerroute om samen met een volwassene te gebruiken, geen volledig door ouders gecureerde kinderapp.

**Waarom:** de interface verlaagt de tekst- en productielast voor jonge beginners. Onderzoek naar gedeeld prentenboeklezen ondersteunt vooral ouder-kindinteractie rond beelden en taal, niet de claim dat een zelfstandige quiz-app hetzelfde effect heeft. Gebruik de modus daarom samen: luister, wijs een plaatje aan en bespreek het woord.

Bron: Dowdall et al. (2019/2020), systematische review en meta-analyse van 19 RCT's bij jonge kinderen: https://doi.org/10.1111/cdev.13225

## 3. Darija-correcties en veilige uitfasering

**Bestanden:** `app/web/course.js`, `app/web/course3.js`, `app/web/course5.js`, `app/web/course6.js`, `app/web/index.html`, `app/server.py`, `tools/pregenerate.py`

| Les-ID | Latijn | Wijziging |
|---|---|---|
| `body` | `dahri` | Arabisch `ضهري` → `ظهري`. |
| `v5` | `7ell b ssarut` | `حل الساروت` → `حل بالساروت`, zodat 'met de sleutel' ook in het Arabisch staat. |
| `v5` | `skhkhen l7lib` | `سخن الحليب` → `سخّن الحليب`, met shadda voor de verdubbelde medeklinker. |
| `pharmacy` | `dwa d lk7ba` | De oude Arabische term `دوا د الكحبة` heeft een ongewenste/vulgaire lezing en wordt niet meer in nieuwe oefeningen of nieuwe audio gebruikt. De bestaande Latin-sleutel blijft in het cursusbestand en wordt via `DARIJA_RETIRED_ITEMS` uit actieve items gefilterd. Nieuwe vorm toegevoegd: `دوا ديال الكحة` — `dwa dyal lk7a` — 'hoestmiddel'. |
| `barber` | `bghit n7essen` | Betekenis aangepast naar 'Ik wil mezelf verbeteren/opknappen'; aparte zin toegevoegd: `بغيت نقص شعري` — `bghit n9ess sh3ri` — 'Ik wil mijn haar laten knippen'. |
| `barber` | `7essen ll7ya` | Betekenis aangepast van 'Scheer de baard' naar 'Maak de baard netjes'. |
| `manners` | `lm9abla` | Betekenis aangepast naar 'ontmoeting of gesprek/interview' in plaats van gastvrijheid. |
| `wishes` | `l3washr` | Nederlandse betekenis specifieker gemaakt: gezegende religieuze dagen/periodes. |
| `proverbs` | `kul 3otla fiha khir` | Vertaling aangepast naar 'In elke vrije dag of vakantie zit iets goeds'. |

De oude hoestterm is bewust niet uit het cursusbestand verwijderd: dat zou tegen de voortgangsregel ingaan. Hij wordt niet langer getoond of ingepland. De bestaande MP3-cache wordt niet automatisch gewist; oude audiobestanden kunnen nog op schijf staan totdat de beheerder die bewust opruimt.

**Dialectcontrole blijft nodig:** deze wijzigingen vervangen geen controle door iemand uit Larache. Vooral register, lokale woordkeuze en spreeknatuurlijke formuleringen moeten door familie of een andere lokale spreker worden bevestigd. Er is geen bestaande Latijnse vorm hernoemd of verwijderd.

## 4. Serverbeveiliging en betrouwbaarheid

**Bestanden:** `app/server.py`, `install.sh`, `update.sh`, `.env.example`, `LEESMIJ.md`

- **Fail closed bij accountbestand:** een ontbrekend `users.json` betekent nog steeds bewust 'geen accounts ingesteld'. Een bestaand maar ongeldig/corrupt bestand leidt niet meer tot een lege gebruikerslijst en dus onbedoeld open toegang; het verzoek faalt in plaats daarvan.
- **Sessieverlooptijd:** sessies verlopen na 30 dagen aan serverzijde en de cookie gebruikt dezelfde maximale leeftijd. De cookie blijft HttpOnly en SameSite=Lax en krijgt Secure als de request via HTTPS binnenkomt.
- **Wachtwoordwijziging:** bij wijziging van het eigen wachtwoord worden alle bestaande sessies van die gebruiker ingetrokken en moet opnieuw worden ingelogd.
- **Bestandsrechten:** data-root en de directories voor audio en voortgang worden op `0700` gezet; nieuwe voortgangsbestanden op `0600`. De systemd-service gebruikt `UMask=0077`.
- **TTS-healthcheck:** de uitzondering op accountauthenticatie is niet langer gebaseerd op het IP-adres localhost. De healthcheck gebruikt een aparte Bearer-token. `install.sh` genereert automatisch een willekeurige token als die nog ontbreekt; `update.sh` gebruikt die token.
- **Veiliger deployen:** `git reset --hard origin/main` is vervangen door `git merge --ff-only origin/main`. Een lokale afwijking wordt niet stilzwijgend overschreven.
- **Gratis-only TTS:** serverselectie dwingt Edge TTS af; Azure en OpenRouter TTS worden niet gebruikt, ook niet als oude instellingen nog in `.env` staan.
- **Gratis-only OpenRouter-chat:** OpenRouter wordt alleen als fallback gebruikt als de modelnaam eindigt op `:free`.

**Belangrijke nuance:** de server kan niet controleren of een Google AI Studio/Gemini-project aan een betaalde Cloud Billing-account gekoppeld is. Gebruik een Gemini-project zonder betaalde facturatie en houd rekening met gratis quota. De code kan de prijsvoorwaarden van externe aanbieders niet garanderen. Edge TTS is een onofficiële externe dienst; gecachete MP3's blijven bruikbaar als de dienst verandert.

## 5. Documentatie en onderhoud

- `CLAUDE.md` verwijst naar dit overdrachtsdocument en beschrijft de nieuwe typevraag en token-healthcheck.
- `LEESMIJ.md` beschrijft de kindmodus, veiligere updates en het gratis-providerbeleid.
- Het geheugensysteem is nu expliciet omschreven als **FSRS-geïnspireerd eigen model**, niet als een volledige implementatie van FSRS. De bestaande formule en opgeslagen velden zijn niet gewijzigd.

## 6. Onderzoeksinzichten en bewuste keuzes

1. **Retrieval practice:** de nieuwe typevraag zet een deel van herkenning om in zelfstandig ophalen. Rowland (2014): https://doi.org/10.1037/a0037559.
2. **Spacing bij tweede-taalverwerving:** bestaande gespreide herhaling blijft behouden; het eigen model is niet vervangen door officiële FSRS-code. Kim & Webb (2022) vonden een middelgroot tot groot effect van gespreid oefenen voor tweedetaalleren; langere tussenpozen waren gunstiger dan korte bij uitgestelde toetsen. https://doi.org/10.1111/lang.12479.
3. **Samen taal rond afbeeldingen:** de kindmodus is visueel en bedoeld om samen te oefenen. Dowdall et al. vonden in een meta-analyse van 19 RCT's positieve effecten van gedeeld prentenboeklezen op expressieve en receptieve taal. Dit ondersteunt ouder-kindinteractie, niet een claim dat de app hetzelfde effect heeft. https://doi.org/10.1111/cdev.13225.

**Bewust niet gewijzigd:** de volledige SRS-formule, bestaande les-ID's, bestaande Latijnse vormen, opslagstructuur, accounts en wachtwoordhashes. Uitgebreidere luisterscènes, een ouder-kindverhaalmodus en gescheiden kindvoortgang zijn goede volgende stappen, maar vragen om extra inhoud en testen.

## 7. Tests en validatie

Uitgevoerd tijdens deze review op de actuele branch:
- Alle zes cursusbestanden geladen in een JavaScript VM: 133 lessen; 3006 items op main en 3008 op deze branch (+2 nieuwe woordvormen). De oude hoest-entry bleef aanwezig.
- Geen dubbele Latijnse vormen binnen een les.
- Geen verkeerd gevormde woordrecords.
- Het inline JavaScript in `index.html` parseert in V8.
- De oude sleutel `pharmacy|dwa d lk7ba` is aantoonbaar nog aanwezig.

Verder toegevoegd: `tests/check.sh`, `tests/check_course.js` en een GitHub Actions-workflow. Die controleert Python-syntax, JavaScript-syntax, unieke sleutels en dat geen bestaande les-ID of Latijnse vorm is verwijderd. De workflow moet na push/pull request op GitHub draaien; dit document beweert niet dat een live Debian-server of browser-end-to-endtest is uitgevoerd.

## 8. Resterende aandachtspunten

- Laat iemand uit Larache de taalwijzigingen controleren, vooral de nieuwe apotheek- en kappersformuleringen.
- Er is nog geen aparte brute-force rate limiting op loginpogingen.
- Een volledige CSRF- en XSS-audit is niet uitgevoerd; behandel cursusbestanden als vertrouwde code en accepteer geen onveilige HTML uit issues.
- Maak en test een back-up/restore van `/var/lib/darija` voordat de wijzigingen op de eigen server worden uitgerold.
- Houd de server alleen op LAN/Tailscale/WireGuard en stel de poort niet rechtstreeks publiek open.
- Controleer na de eerste deploy `sudo journalctl -u darija -n 50` en de TTS-status op de beheerpagina.

## 9. Uitrollen

Na review en merge naar `main`:

```bash
sudo /opt/darija-src/update.sh
sudo systemctl status darija
sudo journalctl -u darija -n 50
```

De update roept `install.sh` aan wanneer er een nieuwe commit is; daarmee wordt een ontbrekende healthcheck-token aangemaakt en de service opnieuw gestart. De voortgangsdata blijft in `/var/lib/darija`.

## 10. Aanpassingen na de tweede review (13 december 2026)

Na controle door Claude en op verzoek van Halil:

- **Kindmodus verwijderd.** Niet nodig voorlopig; bovendien leunde hij sterk op luistervragen, terwijl Halils
  Marokkaanse vrouw hoorde dat de computerstem vaak verkeerd uitspreekt. Sectie 2 hierboven geldt niet meer.
- **Audio-script werkte niet meer met accounts.** Door het weghalen van de localhost-uitzondering kreeg
  `tools/pregenerate.py` op elke zin 401. Nu mag `/api/tts` (net als `/api/tts-check`) met de servertoken
  `TTS_CHECK_TOKEN`; het script leest die uit `/opt/darija/.env`. `/api/tts` blijft voor browsers achter de login.
- **Uitfasering van `pharmacy|dwa d lk7ba` teruggedraaid.** كحبة (k7ba) is het gewone Marokkaanse woord voor
  hoest; het vulgaire woord is قحبة (9a7ba). De toegevoegde vorm `dwa dyal lk7a` is weer weg (stond nooit op main).
  Het mechanisme `DARIJA_RETIRED_ITEMS` blijft bestaan maar is leeg.
- **Lesvoortgang telt alleen actieve items.** Daardoor kan een uitgefaseerd item een les nooit meer op 95% vastzetten
  (dat blokkeerde eerder de laatste vier lessen).
- **Vertalingen teruggezet naar de oorspronkelijke versie** (in afwachting van controle door de familie):
  `kul 3otla fiha khir` = elk oponthoud heeft zijn goede kant; `lm9abla` = ontvangst, gastvrijheid;
  `bghit n7essen` = ik wil me laten knippen; `7essen ll7ya` = scheer de baard. De nieuwe zin `bghit n9ess sh3ri`
  en de overige correcties (ظهري, بالساروت, سخّن, l3washr) blijven.
- **Wachtwoord wijzigen** stuurt je nu naar het inlogscherm, omdat de sessie wordt ingetrokken.
