# Grok-advies bij fase 2–4

15 december 2026 · Beoordeling door Grok van het implementatieplan in `docs/reviews/claude-didactische-audit-2026-12-14.md`, afgezet tegen de actuele code en lesinhoud op **main** (commit `2dc5b5a`).

Dit bestand past **geen code of lessen** aan. Het is alleen advies.

## Uitgangspunten die ik aanhoud (vaste app-regels)

Deze regels zijn leidend voor alles wat hieronder staat. Waar Claude’s plan daarmee botst, zeg ik dat expliciet.

1. **Antwoorden alleen met woordtegels** in de juiste volgorde. Nooit typen.
2. **Algemeen Marokkaans Darija** — geen noordelijke varianten en geen fusha als doelvorm.
3. **Geen moedertaalspreker beschikbaar** om woordenlijsten te controleren. Daarom stel ik **niets** voor dat daarvan afhangt (geen nieuwe zinnen die “eerst langs je vrouw” moeten, geen “eerst valideren in Larache”, geen bulk-correcties op twijfelachtige items).
4. **Alles blijft gratis** — geen betaalde diensten.
5. **Antwoorden zijn tekst**, met hooguit een plaatje ernaast. Geen oefeningen met alleen audio.

Ik heb gecontroleerd op main:

- `makeQ` in `app/web/index.html`: bij `build` worden precies **twee willekeurige extra tegels** uit andere items gehaald; er is geen pedagogische distractorlogica.
- Controle bij `build`: exacte stringmatch na `norm` op de aaneengeschakelde tegels. **Eén** volgorde telt. Geen tweede poging, geen markering van welke tegel fout was, geen korte regel uitleg.
- `build` alleen als de Latijnse vorm **≥ 3 woorden** heeft (~21% van de items, zoals Claude telt).
- 13 grammaticalessen, allemaal in niveau 1–4 (`gpron` … `gcomp`). `gpast`-uitleg staat in `course.js` en is intern inconsistent met veel voorkomende vormen elders in de cursus.
- Les-id’s die Claude als dialoogmateriaal noemt bestaan echt: o.a. `visit`, `phone`, `resto`, `market`/`market2`, `react`, `story`, `stories2`, `invite`, `phone2`, `inlaws`.
- Werkwoorden: kale lijsten in o.a. `verbs1`, `verbs2`, `v3`–`v8`; ik-vormen pas in `kan` en `pastI` (niveau 17).

---

## Fase 2 — Betere tegels

Claude koppelt hieraan voorstellen **4** (gerichte extra tegels), **5** (feedback + tweede poging), **11** (homografen/synoniemen) en **12** (plaatjes).

### Wat klopt

**Zeker (zichtbaar in de code):**

- Extra tegels zijn nu willekeurig. In `makeQ`:

  ```js
  const extra = shuf(others.flatMap(...)).filter(...).slice(0, 2)
  ```

  Dat toetst geen persoon, tijd of ontkenning. Claude’s kritiek is terecht.

- Na een fout ziet de leerder alleen “Juiste antwoord: …” (`after` in `runQuiz`). Er is geen highlight van foute tegels en geen tweede poging met dezelfde set.
- Er telt maar één woordvolgorde (`norm(pick…).join("") === norm(it.lat)`). Tijdwoorden als `lbare7`, `ghedda`, `daba` die in echte zinnen zowel voor- als achteraan kunnen, worden zo ten onrechte afgestraft als de cursuszin ze op één plek heeft staan.
- Homografen in meerkeuze/tegels zijn een reëel risico zolang de pool op Latijnse vorm of losse woorden put zonder betekenisfilter.

**Didactisch sterk in Claude’s voorstel 4 en 5:**

- Gerichte distractors (verkeerde persoon / tijd / ontkenning) zijn de standaardmanier om *form-focused* practice te krijgen zonder te typen.
- Markeren + één korte regel + één herkansing past bij wat we weten over corrigerende feedback in CALL (Claude noemt Heift 2004 en Li 2010 terecht als steun, niet als dogma).

Concrete voorbeelden die **nu al in de cursus** staan en baat hebben bij gerichte tegels (geen nieuwe woorden nodig):

| Les-id | Item (latijn ≈ betekenis) | Gerichte extra tegels (uit bestaande vormen) | Wat ze toetsen |
| --- | --- | --- | --- |
| `gneg` / zinnen met `ma…sh` | `ma kanshrabsh l9ahwa` (Ik drink geen koffie) | `kanshreb`, `katshrabsh` | ontkenning vergeten; verkeerde persoon |
| `visit` | `jina lbare7` (We zijn gisteren gekomen) | `jit`, `ghadi` | ik i.p.v. wij; toekomst i.p.v. verleden |
| `long` | `lbare7 mshit l lb7er m3a ddrari` | `mshina`, `nmshi` | wij i.p.v. ik; tegenwoordige/toekomstige stam |
| `cafe` | `3tini wa7ed atay 3afak` | `3tih`, `bghiti` | geef *hem*; jij-vorm |
| `resto` / `market2` | zinnen met `sh7al` / bestellen | bestaande personen en hoeveelheden uit dezelfde lessen | persoon en hoeveelheid |

### Wat ontbreekt of te mager is

1. **Geen concrete data-structuur** voor “soort fout” per extra tegel. Zonder dat kan feedback 5 niet betrouwbaar de juiste ene regel kiezen. Claude zegt dat elke extra tegel het soort fout meedraagt — goed idee, maar het plan beschrijft niet *waar* die metadata leeft (hardcoded regels in JS? annotatie per item? gegenereerd uit bestaande grammaticalessen?).
2. **Geen fallback** als er geen zinvolle distractor te maken is (korte items, zeldzame patronen). Dan mag de app gerust terugvallen op de huidige willekeurige extra’s in plaats van niets of iets verkeerds.
3. **Homografen (11)** worden in fase 2 gezet, maar de veilige aanpak is vooral *filteren in de pool*, niet “nieuwe zinnen bedenken”. Dat past bij de regel “geen native check”.
4. **Plaatjes (12)** horen inhoudelijk bij fase 2 alleen voor zover ze oefenfouten veroorzaken (ontkenning negeren, verkeerd trefwoord). Cosmetische svg’s kunnen later.
5. Claude noemt “vrije plek voor tijdwoorden” in de fasetabel maar werkt het niet uit in de voorbeelden. Dat is wél belangrijk: anders blijft exacte volgorde-match een stille straf op legitieme variatie.

### Wat ik anders zou doen (volgorde binnen fase 2)

**Aanbevolen volgorde (zekere winst eerst, geen nieuwe inhoud):**

1. **Feedback + tweede poging (voorstel 5), minimaal**  
   - Bij fout: rode markering op tegels die niet in de doelszin horen of op de verkeerde plek staan (vergelijking tegel-voor-tegel met de doelszin is voldoende als eerste versie).  
   - Eén vaste korte regel uit een *kleine* tabel van patronen die de cursus al uitlegt (`ma…sh`, `ka-` vs verleden, `ghadi`, `dyali/dyalek`, `bghit/bghiti`).  
   - Exact één herkansing met dezelfde tegels; daarna het goede antwoord zoals nu.  
   - **Geen** afhankelijkheid van nieuwe zinnen of native check.

2. **Gerichte extra tegels (voorstel 4), regelgebaseerd op bestaande vormen**  
   Bouw een kleine, expliciete generator in JS die *alleen* vormen aanpast die al in de cursus voorkomen, bijvoorbeeld:
   - persoon: `kan-` ↔ `kat-` ↔ `kay-` / `bghit` ↔ `bghiti` / `mshit` ↔ `mshina`  
   - ontkenning: wel/niet `ma` + `-sh`  
   - tijd: `ka-` vs kale verleden vs `ghadi`  
   Als de generator niets zinnigs vindt → huidige random extra’s.  
   Voorbeeld uit `visit`: bij `fu9ash jitu?` / `jina lbare7` zijn `jit` en `nmshiw` sterkere distractors dan een willekeurig woord uit `animals`.

3. **Meerdere geldige volgordes voor een *whitelist* van tijd-/plaatswoorden**  
   Alleen woorden die in de cursus al vrij bewegen (`daba`, `ghedda`, `lbare7`, eventueel `inshallah`). Geen open “alles mag”. Zeker verbetering t.o.v. één stringmatch; de whitelist moet uit de bestaande lessen komen, niet uit intuïtie over Larache.

4. **Homograaf-filter in optie-/tegelpools (deel van 11)**  
   Gebruik betekenis zonder haakjes + lescontext. Geen nieuwe items.

5. **Plaatjes: alleen schadelijke gevallen (deel van 12)**  
   Geen plaatje bij betekenissen met “niet / geen / zonder / nooit”; trefwoorden die aantoonbaar het verkeerde object tonen (Claude noemt suiker/zout — dat is controleerbaar in `pics.js` zonder native speaker). Rest uitstellen.

**Vermoeden (niet zeker):**  
Drie extra tegels i.p.v. twee kan helpen bij langere zinnen (`long`, `stories2`), maar vergroot ook de kans op toevallig een tweede geldige zin. Beter eerst gerichte *kwaliteit* van twee tegels, dan pas aantal ophogen met een check “extra mag geen andere correcte zin vormen”.

**Niet doen in fase 2:**  
Nieuwe voorbeeldzinnen met sterretje uit Claude’s tabellen als die nog niet in de cursus staan. Dat schendt de “geen native check”-regel.

---

## Fase 3 — Grammatica die terugkomt

Claude koppelt hieraan voorstellen **6** (werkwoorden in zinnen), **9** (grammatica terug + kaart “Even herhalen”), verplaatsen van `kan`/`pastI`, en “elke maand een grammaticales”.

### Wat klopt

**Zeker:**

- Na niveau 4 is er **geen** grammaticales meer, terwijl `CLAUDE.md` minstens één per nieuw niveau vraagt. De inventaris-tabel van Claude klopt met wat in de course-bestanden staat.
- Niveau 7 (`v3`–`v8`) is vrijwel alleen kale werkwoorden (~1,08 woord/item). Productief nut is laag tot je ze in zinnen en in de ik-vorm ziet.
- `kan` en `pastI` staan in niveau 17 terwijl de werkwoordmassa in 5 en 7 zit. De voortgangssleutel is les-id + Latijnse vorm; verplaatsen van een hele les verandert geen bestaande keys van items *binnen* die les, maar wél wanneer de les in het pad verschijnt. Claude heeft gelijk dat dit alleen met expliciet akkoord moet.
- De `gpast`-note in `course.js` presenteert voor “gewone” werkwoorden een eenvoudige uitgang `-t/-ti/...` op de hij-vorm (`shrebt`). Elders in de cursus komen systematisch andere ik-vormen voor (o.a. in `pastI` en verhalende zinnen). **Dat de uitleg en de latere items niet dezelfde regel vertellen, is een bevestigde inconsistentie in de bestanden** — los van welke variant “juister” is in Larache.

**Didactisch terecht:**

- Werkwoorden alleen als lemma oefenen levert herkenning op, geen gebruik. Korte zinnen met ik-nu / ik-verleden / ghadi zijn de logische brug — **mits** die zinnen al bestaan of uit bestaande tegels zijn opgebouwd.

### Wat ontbreekt of riskant is

1. **“Elke maand één grammaticales” met een lange nieuwe lijst** (lidwoord/zonneletters, meervoud, aanwijzers, deelwoorden, getal+N, rah/rani, lli)  
   Dat is inhoudswerk. Zonder native check mogen nieuwe voorbeeldzinnen en nieuwe paradigmatabellen **niet** als vanzelfsprekend worden toegevoegd. Beperk fase 3 tot: (a) herstellen van *bestaande* uitlegteksten waar de cursus zichzelf tegenspreekt, (b) herhalen van patronen die al in niveau 1–4 staan, (c) zinnen die al in de course-bestanden staan.

2. **Kaart “Even herhalen” na twee keer dezelfde soort fout**  
   Goed idee, maar hangt af van betrouwbare foutdetectie uit fase 2. Zonder fase 2 eerst wordt “soort fout” geraden.

3. **Verplaatsen van `kan` en `pastI`**  
   Technisch mogelijk, maar het verandert het leerpad voor iedereen die nog niet bij 17 is. Claude vraagt terecht om akkoord; ik zou het **niet** in dezelfde PR stoppen als nieuwe oefenlogica.

4. **Nieuwe items “per veelgebruikt werkwoord drie zinnen”**  
   Dat is precies het type woordenlijstwerk dat native check zou vragen. **Niet doen** onder de huidige regel. Alternatief hieronder.

### Wat ik anders zou doen (volgorde binnen fase 3)

1. **Eerst: `gpast`-uitleg in lijn brengen met wat de cursus *zelf* elders al gebruikt**  
   Alleen tekst/table in de existing `gpast`-les. Geen nieuwe audio-afhankelijke Arabische keys wijzigen tenzij strikt nodig. Doel: stoppen met twee conflicterende regels in één app.  
   *Zeker nuttig. De precieze formulering moet de bestaande items in `pastI`, `story`, `stories2`, `visit` (bijv. `jina lbare7`, `jitu`) als bron gebruiken — niet een externe grammatica.*

2. **Kaart “Even herhalen” alleen voor patronen uit de 13 bestaande grammaticalessen**  
   Voorbeeld: na herhaalde fouten met `ma…sh` → één regel uit `gneg` + drie contrastvragen met **bestaande** items (`ma kanshrabsh` vs `kanshreb`, etc.). Zelfde voor `ka-` (`gpres`), `ghadi` (`gfut`), `dyal-` (`gposs`).  
   *Zeker: herhaalt bekende stof. Vermoeden: de drempel “twee keer dezelfde soort fout” is een redelijke start; fine-tunen kan later met telemetrie als die er is.*

3. **Werkwoorden in zinnen zonder nieuwe lemma’s**  
   Gebruik `ctxFor`-achtige logica die de app al heeft: een bekend kort woord wordt geoefend binnen een **bestaande** langere zin uit dezelfde of eerdere les.  
   Voorbeelden die al bestaan:
   - `long`: `lbare7 mshit l lb7er m3a ddrari`  
   - `visit`: `jina lbare7`, `fu9ash jitu?`  
   - `story` / `stories2`: verhalende zinnen met verleden vormen  
   Zo oefen je `mshit` / `jina` productief met tegels zonder 3×153 nieuwe zinnen te schrijven.

4. **`kan` en `pastI` pas verplaatsen na expliciet akkoord, in een aparte kleine PR**  
   Inhoudelijk eens dat ze dichter bij niveau 5–7 horen; procesmatig gescheiden houden van feedback/tegelwerk.

5. **Nieuwe grammaticalessen (lidwoord, meervoud, …) uitstellen** tot er wél een betrouwbare inhoudscheck is, of tot je ze strikt opbouwt uit zinnen die **al** in niveau 13–16 staan (`ask`, `answer`, `past`, `future`, …) zonder nieuwe vormen te introduceren.

**Vermoeden:**  
De grootste leerwinst in fase 3 zit niet in “meer paradigma’s”, maar in het feit dat niveau 5–12 nu maandenlang bijna geen tegelzinnen en geen terugkerende grammatica-uitleg heeft. Mini-herhaling van de 13 bestaande lessen + bestaande lange zinnen dichten dat gat sneller dan een nieuwe meervoudsles.

---

## Fase 4 — Verrijken

Claude koppelt hieraan voorstellen **7** (vaste combinaties), **8** (verhalenmodus), **10** (prijzen in ryal), **14** (Arabisch lezen, optioneel).

### Wat klopt

- **Vaste combinaties (7)** zijn didactisch zinvol: veel korte items komen nooit in een zin terug. Kaders als `3tini … 3afak`, `fin …?`, `bghit …` bestaan deels al als hele items (`cafe`: `3tini wa7ed atay 3afak`; `num`: `bsh7al hada?`).
- **Verhalenmodus (8)** past bij bestaand materiaal: `story`, `long`, `stories2`, dagdelen `morning`/`afternoon`/`evening`/`weekend`. Die lessen worden nu als losse items in willekeurige volgorde gevraagd; volgorde is hier wél betekenisvol.
- **Ryal/dirham** staat al in `num` (`ryal` = “Rial (20 rial = 1 dirham)”), maar wordt niet productief geoefend. Het *probleem* is terecht benoemd.
- **Arabisch lezen (14)** terecht optioneel; past bij de vraag in Claude’s samenvatting of lezen een doel is.

### Wat ontbreekt of botst met de vaste regels

1. **Ryal (10): “Eerst valideren hoe men in Larache prijzen noemt”**  
   Dat mag onder de huidige opdracht **niet** de blokkerende stap zijn. Of je bouwt een oefening strikt op wat al in `num` staat (20 ryal = 1 dirham; `3ishrin derhem`, `mitin`, …), of je laat het liggen. Geen nieuwe prijsjargonlijst.

2. **Vaste combinaties met sterretje-zinnen** (`*3tini lfershita 3afak`)  
   Als `lfershita` of de exacte combinatie niet bestaat, is dat nieuwe inhoud. Liever alleen combinaties waarvan alle tegels al als items voorkomen.

3. **Verhalenmodus** is groot (UI + voortgang + drie begripsvragen + nabouwen + zinnen ordenen). Claude schat “groot (vooral inhoud)” — eens. Zonder native check moeten begripsvragen en afleiders uit bestaande Nederlandse betekenissen en bestaande Darija-zinnen komen, niet uit nieuw bedachte twists.

4. **Fase 4 na 2 en 3** is logisch, maar **onderdelen van 7 en 8 kunnen earlier** als “dunne” versies:
   - Combinatie-oefening = eigenlijk een `build` met vast kader (fase 2-technologie).
   - Verhaal in volgorde = hergebruik van dialoog-/chat-UI uit fase 1, niet per se een nieuw subsysteem.

### Wat ik anders zou doen (volgorde binnen fase 4)

1. **Dunne verhalenmodus op bestaande lessen** (`story`, `stories2`, eventueel `visit` als pseudo-verhaal)  
   - Toon items in vaste array-volgorde (zoals ze in `w:[]` staan), met tekst (+ audio zoals nu, niet audio-only).  
   - Daarna 2–3 meerkeuze-begripsvragen waarvan vraag en opties uit de **Nederlandse** betekenissen van diezelfde items komen.  
   - Daarna 1–2 zinnen nabouwen met tegels (fase-2-logica).  
   - Nog geen “zinnen als tegels ordenen” in v1 — dat is extra UI.

2. **Vaste combinaties alleen met bestaande tegels**  
   Voorbeeldkaders die al support hebben in de data:
   - `3tini … 3afak` (`cafe`, `resto`)  
   - `bghit …` / `bghiti …?`  
   - `bsh7al …?` (`num`, `market`)  
   - `fin …?` / `fu9ash …?` (`go`, `visit`)  
   Extra tegels: opnieuw persoon/politeness (`3tih`, `bghiti`, `afak` vs `3afak` alleen als beide bestaan).

3. **Ryal-rekenen strikt binnen `num`-feiten**  
   Voorbeeld (geen nieuwe culturele claims): “`mitin ryal` — hoeveel dirham volgens de les?” Opties: 10 / 200 / 20. Feedback verwijst naar de zin in `num`, niet naar “zo zeggen ze het in Larache”.  
   *Zeker veilig t.o.v. de regels. Vermoeden: beperkte leerwinst, dus lage prioriteit.*

4. **Arabisch lezen** alleen na expliciete ja van Halil; geen invloed op de hoofd-leerlijn.

---

## Dwarsverbanden met fase 0–1 (kort, voor context)

Niet gevraagd om die fasen te herontwerpen, maar ze raken 2–4:

- Claude’s fase 0b en delen van 1 hangen aan **validatie door een moedertaalspreker**. Onder de huidige regels is die route **geen harde voorwaarde** voor fase 2. Fase 2 kan (en moet) starten op pure code-/didactiekwinst met bestaande items.
- Fase 1 (Reageer-paren, dialoogmodus) is inhoudelijk sterker dan fase 4-verhalen voor dagelijks gebruik, en gebruikt grotendeels bestaande paren (`mbruk` / `llah ybarek fik`, `salamu 3likum` / `w 3likum salam`, items uit `react`, `visit`, `wishes`). Als er capaciteit is vóór zware fase-3-inhoud, blijft fase 1 de hoogste leerwinst — maar dat ligt buiten de gevraagde scope behalve waar het fase 2–4 raakt.
- Praten met AI-opties: blijft gratis als dezelfde sleutel wordt gebruikt; antwoorden moeten tegel-/optieklik blijven, geen tekstveld (regel 1). Claude zegt dat terecht in voorstel 3.

---

## Samenvatting Grok

Geprioriteerde aanbevelingen. **Z** = zekere verbetering op basis van code/lessen. **V** = vermoeden / secundair.

### P0 — Doe dit eerst (fase 2, geen nieuwe lesinhoud)

1. **Z** Implementeer bij `build`: markeer foute/overbodige tegels, toon **één** korte regel uit een vaste tabel gekoppeld aan patronen uit `gneg` / `gpres` / `gfut` / `gposs` / persoon (`bghit`–`bghiti`, `mshit`–`mshina`, …), en geef **exact één** herkansing met dezelfde tegels.
2. **Z** Vervang willekeurige extra tegels door een kleine regelgebaseerde generator (persoon, tijd, ontkenning) die alleen bestaande cursusvormen emit; fallback naar huidige random extra’s.
3. **Z** Whitelist beperkte volgordevrijheid voor tijdwoorden die al in de cursus vrij voorkomen (`daba`, `ghedda`, `lbare7`, …).
4. **Z** Filter homografen/synoniemen in optie- en tegelpools op betekenis (zonder haakjes) — geen nieuwe items.
5. **Z** Plaatjes: blokkeer bij ontkenning in de betekenis; herstel alleen aantoonbaar verkeerde trefwoorden in `pics.js`.

### P1 — Fase 3 zonder native-afhankelijkheid

6. **Z** Breng `gpast`-uitleg in overeenstemming met de vormen die de cursus elders al gebruikt (`pastI`, `story`, `visit`, …); alleen note/table, geen massale key-wijzigingen.
7. **Z** “Even herhalen”-kaart alleen voor de 13 bestaande grammaticalessen, getriggerd door herhaalde fouten van hetzelfde patroon (vereist P0-foutdetectie).
8. **Z** Productief oefenen van werkwoorden via bestaande lange zinnen (`long`, `story`, `stories2`, `visit`) in plaats van 3 nieuwe zinnen per lemma.
9. **V/proces** Verplaats `kan` en `pastI` alleen in een aparte PR na expliciet akkoord.
10. **Uitstellen** Nieuwe grammaticalessen (meervoud, aanwijzers, deelwoorden, …) tot inhoud veilig zonder native check kan, of strikt uit bestaande zinnen in niveau 13+.

### P2 — Fase 4 dun en veilig

11. **Z** Dunne verhalenmodus: vaste volgorde van bestaande `w:[]`, begripsvragen uit bestaande NL-betekenissen, nabouwen met fase-2-tegels. Eerst `stories2` / `story`.
12. **Z** Vaste combinaties alleen waar alle tegels al bestaan (`3tini … 3afak`, `bsh7al …?`, `bghit …`).
13. **V** Ryal-rekenen uitsluitend op de rekenregel die al in `num` staat; lage prioriteit.
14. **Uitstellen** Arabisch-leesmodus tot Halil lezen als doel kiest.

### Harde “niet doen” onder de huidige regels

- Geen blokkade van fase 2 op “vrouw loopt validatielijst na”.
- Geen nieuwe sterretje-zinnen of nieuwe woordenlijsten die native beoordeling nodig hebben.
- Geen oefeningen met alleen audio; geen terugkeer van typen.
- Geen betaalde API’s of diensten.
- Geen stille merge; alles via review-PR’s zoals Claude ook voorstelt.

### Voorgestelde volgorde van PR’s (alleen advies)

1. `fase-2a-feedback-herkansing` (P0.1)  
2. `fase-2b-gerichte-tegels-volgorde` (P0.2–P0.3)  
3. `fase-2c-filters-plaatjes` (P0.4–P0.5)  
4. `fase-3a-gpast-tekst-en-herhaalkaart` (P1.6–P1.7)  
5. `fase-3b-werkwoorden-via-bestaande-zinnen` (P1.8)  
6. Eventueel `fase-3c-kan-pastI-verplaatsen` na akkoord (P1.9)  
7. `fase-4a-verhaal-dun` + `fase-4b-combinaties` (P2)

Fase 1 (gesprekken/Reageer) blijft inhoudelijk de grootste leerwinst naast fase 2; als die parallel kan zonder nieuwe unvalidated zinnen, niet tegenhouden — maar fase 2 hoeft er niet op te wachten.
