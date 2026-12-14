# Darija daily – onderhoud

Cursus Marokkaans-Arabisch (Darija zoals in Larache) voor Halil, Nederlandstalig.
De app draait alleen op Halils **Debian-server** (deze repo): `app/server.py` + `app/web/`. De server doet elke
week `git pull` via `update.sh` en maakt daarna audio voor nieuwe zinnen. De vroegere claude.ai-versie is op
Halils verzoek verwijderd (december 2026); maak die niet opnieuw.

## Structuur van de inhoud

- `app/web/course.js` begint met `window.COURSE=[...]`; elk volgend bestand `courseN.js` doet
  `window.COURSE.push({...},{...});`.
- Een les: `{lv:<niveau>,id:"<uniek>",t:"<Nederlandse titel>",ar:"<kort Arabisch label>",w:[[arabisch, latijn, nederlands], ...]}`.
  Grammaticales krijgt ook `g:1,note:"<uitleg in het Nederlands, mag <b>>",table:[[vorm,betekenis],...]`.
- Latijnse spelling in chatstijl: 3=ع, 7=ح, 9=ق, gh=غ, kh=خ, sh=ش, dubbele medeklinker = lang.
- Binnen één les moet elke Latijnse vorm uniek zijn (die vorm is de sleutel voor de voortgang).
  Bestaande lessen en hun Latijnse vormen nooit hernoemen of verwijderen: dan raakt Halil voortgang kwijt.
- De audio hangt aan de Arabische tekst. Krijgen twee woorden hetzelfde Arabisch maar een andere uitspraak
  (n99i maak schoon, n9i schoon), zet dan een shadda bij de verdubbeling (نقّي tegenover نقي). `node tools/check.js`
  waarschuwt hiervoor. Een gewijzigde Arabische tekst krijgt de nacht erna nieuwe Habibi-audio; een echte DODa-opname
  die op de oude tekst matchte, valt dan weg (check `/var/lib/darija/audio-echt` vóór zo'n wijziging).
- Niveaunamen staan in `index.html` in `const LV={...}`. Voeg bij een nieuw niveau een naam toe.
- Elk nieuw bestand moet ook als `<script src="courseN.js"></script>` in `index.html` staan
  (na `shim.js`), direct na het vorige course-bestand en vóór `pics.js`.
- Plaatjes: `app/web/pics.js` koppelt Nederlandse sleutelwoorden uit de betekenis aan een emoji of een eigen
  Marokkaanse svg (`svg:tajine`, `svg:stork`, ...), plus één plaatje per les (`LES`). Bij nieuwe concrete woorden
  (eten, dieren, dingen, plekken) een sleutel toevoegen als die nog ontbreekt. Geen woorden als sleutel die ook
  iets anders betekenen (zoals `bij`, `net`, `haar`): gebruik dan `de bij`, `het net`.

## Maandelijkse uitbreiding

Elke maand één nieuw niveau, in een nieuw bestand `courseN.js`:
- 6 tot 8 lessen, samen ongeveer 150-200 nieuwe items, niet al in eerdere bestanden aanwezig.
- Mix: nieuwe woordenschat (veelgebruikte woorden die nog ontbreken), minstens één grammaticales,
  en minstens twee lessen met langere zinnen (6-14 woorden) en korte dialogen uit het dagelijks leven
  (familie in Larache, kinderen, werk als psychiater, reizen naar Marokko).
- Moeilijkheid loopt geleidelijk op ten opzichte van het vorige niveau.
- Alleen Marokkaans Darija, geen fusha; noordelijke woorden waar dat natuurlijk is.
- Nederlands zonder AI-achtige stijl; betekenissen kort.
- Controleer met `node tools/check.js` (laden, unieke id's, dubbele Latijnse vormen, en schrift dat niet bij de
  uitspraak past) en dat de app-code nog parseert. Kijk elke melding "LET OP" bij nieuwe items na.

## Maandelijkse verbetering (na de uitbreiding)

1. Lees de open GitHub Issues van deze repo. Halil zet daar wensen, fouten en woorden die zijn familie
   anders zegt. Pak wat in één sessie veilig kan, verwijs in de commit naar het issue (`fixes #N`) en
   zet een korte Nederlandse reactie bij het issue. Spellingcorrecties van bestaande woorden: verander
   alleen de Arabische tekst of de Nederlandse betekenis; de Latijnse vorm is de sleutel voor de voortgang.
   Moet een Latijnse vorm echt anders, voeg dan een nieuw item toe in de nieuwe les en laat het oude staan.
2. Doe daarnaast hoogstens één kleine, duidelijke verbetering aan de app (bijvoorbeeld een nieuw
   oefentype of een handigheid), alleen als je die met node/jsdom en de server lokaal kunt testen.
   Niets aan accounts, wachtwoorden, opslagformaat of voortgangssleutels veranderen.
3. Server-code (`app/server.py`, `install.sh`, `update.sh`) alleen aanpassen als een issue daarom vraagt of als een goed onderbouwde beveiligings-/betrouwbaarheidsfout dat noodzakelijk maakt. Documenteer zo'n wijziging en test de deployscripts.
4. Leren uit onderzoek: zoek met web search naar recent onderzoek over taal leren en geheugen (bijvoorbeeld spaced
   repetition/FSRS, retrieval practice, interleaving, dual coding, desirable difficulties, luistervaardigheid,
   tweede-taalverwerving bij kinderen). Kies hoogstens één inzicht dat de app nog niet gebruikt en dat als kleine
   verbetering past (dit mag de verbetering van stap 2 zijn). Noem de bron (link) in de commit en in het bericht
   aan Halil, in één zin uitgelegd. Houd de sectie "Leerlogica" hieronder bij. Geen hypes of losse blogs als bron:
   liefst peer-reviewed onderzoek of een overzichtsartikel.

## Reviewoverdracht december 2026

Lees vóór verdere onderhoudswijzigingen `docs/CLAUDE-HANDOVER-2026-12.md`. Dit document beschrijft de gemaakte wijzigingen, onderzoeksinzichten, compatibiliteitsregels, tests en resterende aandachtspunten. Voer de controles uit met `bash tests/check.sh` en `node tools/check.js`.

## Server: accounts

- `users.json` en `sessions.json` in `/var/lib/darija`; wachtwoorden met scrypt.
- `darija-users add|passwd|admin|del|list` op de server; beheerders kunnen dat ook op `voortgang.html`.
- Zonder accounts is de app open (profiel via `?profiel=`); zodra er één account is, moet iedereen inloggen.
  Daarom kan het laatste account en de laatste beheerder niet worden verwijderd; verwijderen trekt alle sessies in.
  `darija-users` weigert te schrijven als `users.json` onleesbaar is. Minimale wachtwoordlengte: 6 tekens (Halils
  keuze, niet verhogen). Loginlimiet: 5 fouten per IP+naam, 20 per IP, 30 per account per 10 minuten.
- Back-up: `tools/backup.sh` (vanuit `update.sh`), zonder audio, gecontroleerd vóór het opruimen; alleen lokaal
  (bewust geaccepteerd risico: geen bescherming tegen schijfuitval).
- Tests: `npm ci` (alleen jsdom voor de tests) en dan `bash tests/check.sh`.
- Delen buiten huis: Tailscale Funnel (`tailscale funnel --bg 8095` → https://debian-server.taila17b6.ts.net/), geen
  port forward. Verkeer met header `Tailscale-Funnel-Request` wordt geweigerd als er geen accounts zijn.

## Meldingen (sinds 14 dec 2026)

- Na elk antwoord (les, herhaling, gesprek) staat "⚑ Klopt er iets niet? Meld het": de gebruiker tikt een soort aan
  (stem, vertaling, Darija/spelling, plaatje, antwoorden/tegels, iets anders), toelichting mag leeg.
- `POST /api/melding` zet het in `/var/lib/darija/meldingen.json` (laatste 1000) met lesId|latijn, Arabisch, vraagtype en opties.
  Bij soort `audio` wordt het Habibi-bestand meteen verwijderd (nachtrun maakt het opnieuw, tot dan Mouna). Een foute echte
  opname wordt hernoemd naar `.mp3.fout`; `doda_echt.py` zet die niet terug. "Nog fout" (`/api/meldingen/{id}/nogfout`)
  houdt dezelfde melding open in plaats van een nieuwe te maken.
- De beheerder ziet de lijst op `voortgang.html`: ▶ luisteren, "✓ Klopt nu" (afvinken), "✗ Nog fout" (bij de stem: opnieuw laten maken), "Kopieer open meldingen". Halil plakt die bij Claude:
  pak alleen die meldingen aan en controleer niet de hele cursus opnieuw.
- Met `GITHUB_TOKEN` in `/opt/darija/.env` wordt elke melding ook een GitHub-issue (label `melding`, zonder naam van de
  melder: de repo is openbaar). Afvinken op `voortgang.html` sluit het issue. Lees bij onderhoud de open issues met
  label `melding`, los alleen die op en verwijs met `fixes #N`.

## Stem: Habibi eerst, Mouna als reserve (sinds 13 dec 2026)

- Cursuszinnen worden vooraf gemaakt met Habibi-TTS (open Darija-model, https://huggingface.co/Jip7e/habibi-tts-doda-darija,
  Apache-2.0) door `tools/habibi_gen.py` (systemd `darija-habibi.timer`, elke nacht 01:15, max 5 uur, hervatbaar).
  Bestanden: `/var/lib/darija/audio-habibi/<sha1(tekst)>.mp3`. `/api/tts` geeft die als ze bestaan, anders Mouna (Edge).
- Korte woorden (10-23 bytes Arabisch) krijgen in `habibi_gen.py` een iets ruimere lengte (`fix_duration` = schatting + 0,4 s), anders kapte Habibi het eind af. Geen minimumlengte en niets bij heel korte woorden (onder 10 bytes): dan gaat Habibi brabbelen na het woord (14 dec 2026).
- Installatie: `tools/habibi_install.sh` (venv `/opt/darija-habibi`, apart van de app). Proefpagina: `tools/habibi_proef.sh`.
- Echte opnames: `tools/doda_echt.sh` zoekt cursuszinnen die letterlijk in de afgeschermde dataset
  atlasia/DODa-audio-dataset staan en zet die in `/var/lib/darija/audio-echt/<sha1(tekst)>.mp3`. Volgorde in
  `/api/tts`: echte opname, dan Habibi, dan Mouna. Voorbeeldstem voor Habibi: `tools/habibi_stem.sh` (STEM=F1..M3).
- Uitzetten: `DARIJA_VOICE=mouna` in `/opt/darija/.env`. Tempo `SPEED` (0.7) in de service.
- Nieuwe zinnen van de maandelijkse uitbreiding krijgen vanzelf de nacht erna Habibi-audio.
- Maandelijks: kijk (web search) of er een nieuwere versie van het Habibi/Darija-model of een beter open Darija-stemmodel is.
  Niet stil bijwerken (dan klinken oude en nieuwe zinnen anders); meld het Halil met de link, en pas na zijn ja
  het model verversen en `/var/lib/darija/audio-habibi` leegmaken zodat alles opnieuw gemaakt wordt.


`update.sh` test elke week met `POST /api/tts-check` (alleen vanaf localhost) of de stem nog werkt; het resultaat
staat in `/var/lib/darija/tts_status.json` en op `voortgang.html` voor de beheerder.

## Leerlogica (niet zomaar wijzigen)

- Gebruik `hear` (audio zonder tekst) niet standaard: de betrouwbaarheid van Darija-uitspraak door de computerstem moet eerst door een moedertaalspreker zijn bevestigd. `listen` toont tekst en laat tegelijk luisterbegrip oefenen.

- Geheugenmodel per item in `S.srs[key]`: `s` stabiliteit (dagen), `D` moeilijkheid 1-10, `L` aantal fouten,
  `t` laatste herhaling, `d` volgende datum, `b` reeks goed. Gebaseerd op FSRS: kans op onthouden
  R=(1+t/(9s))^-1, volgende herhaling na s dagen. Fout: L+1, D omhoog, s ×0,3, vandaag terug.
- Een les-ronde: 8 nieuwe items, elk twee keer (herkennen of plaatje kiezen, later produceren), plus 3-4 oude
  items (zwakste eerst, `weakOld`) ertussen. Fout gemaakte items komen één keer terug, minstens 5 vragen later en
  nooit naast een vraag over hetzelfde woord (`gapAt`). Foute antwoordopties komen deels uit eerder geleerde lessen.
- Oefentypes: read, pic (sinds 14 dec 2026 geen plaatjes kiezen meer: antwoorden zijn tekst met het plaatje ernaast, Halils keuze), listen (horen, Darija kiezen, met tekst), say, build. Halil wil alleen klikvragen: `type` (zelf typen) wordt sinds december 2026 NIET meer gevraagd. Het type `hear` (alleen
  horen, zonder tekst) is uit de code gehaald en wordt NIET gebruikt: Halils Marokkaanse vrouw hoorde dat de
  computerstem vaak verkeerd uitspreekt, dus geen oefeningen die alleen op de stem leunen.
- Na elk antwoord komt onderin een balk met de mascotte (ooievaar met fez) en een knop Doorgaan/Begrepen; de les gaat niet meer vanzelf verder. Level (uit totale XP) en dagdoel (50 XP, alleen lokaal in `darija-daily-v1-dag`) zijn afgeleid en veranderen het opslagformaat niet.
- Voortgang synchroniseren (sinds 14 dec 2026): `merge` neemt per woord de recentste herhaling (`t`; zelfde dag: meeste
  fouten `L`), voegt eigen woorden samen op de Latijnse vorm, en bij verschillende `r` wint de nieuwste kant helemaal
  (de verliezende kant blijft lokaal in `darija-daily-v1-reserve`). Opslaan gebruikt versiecontrole: ETag bij
  ophalen, `If-Match` bij opslaan; 409/428 = eerst ophalen en samenvoegen.
- Lokale voortgang hoort bij één account (`darija-daily-v1-eigenaar`): een ander account neemt die nooit over.
  Uitloggen slaat eerst op en wist dan de lokale kopie en het dagdoel.
- Lespad/ontgrendelen gebruikt "gezien" (`doneP`: elk woord gevraagd). "Beheerst" (`masteredP`, `b>=2`, gelijk aan
  de teller Woorden) staat ernaast en bepaalt de onderwerpen voor de gesprekspartner. Geen CEFR-labels tonen.
- Voortgang wissen: knop onderaan "Mijn woorden" (twee keer klikken). Zet `S.r` (tijdstip van wissen); `merge` neemt bij
  verschillende `r` de nieuwste kant helemaal over, zodat een ander apparaat de oude voortgang niet terugzet. Eigen woorden blijven.
- Voortgang opslaan/terugzetten: knoppen op dezelfde plek; JSON-bestand `{app,datum,voortgang:S}`. Terugzetten vervangt S en zet `r`
  op nu, zodat de teruggezette voortgang op alle apparaten wint.
- Bekende losse woorden worden in Herhalen soms als zin geoefend (`ctxFor`), vaker naarmate meer lessen af zijn
  (kans 40%, vanaf 10 lessen 55%, vanaf 30 lessen 70%). Ook zinnen bouwen met blokjes komt vaker voor naarmate je verder bent.
