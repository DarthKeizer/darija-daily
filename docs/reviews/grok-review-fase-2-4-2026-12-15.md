# Grok-review van chatgpt/fase-2-4

15 december 2026 · Review van branch `chatgpt/fase-2-4` (commits `1cfe73b` fase 2, `dab390e` fase 3, `e9b492b` fase 4) ten opzichte van `main` (`2dc5b5a`).

Gecontroleerd tegen:

- `CLAUDE.md` op main
- het didactische plan in `docs/reviews/claude-didactische-audit-2026-12-14.md`
- de drie commit-diffs en de resulterende `app/web/index.html`, `course2.js`, `course6.js`, `pics.js`, `tests/check_course.js`, `tests/app/test_fase_4.js`

Vaste app-regels in deze review: alleen woordtegels (geen typen), algemeen Marokkaans Darija, geen native-check voor nieuwe woordenlijsten, alles gratis, antwoorden tekst (+ hooguit plaatje), geen audio-only oefeningen.

CI op de branch (`Validate Darija Daily` run 97) is **success**. Dat zegt vooral dat syntaxis, course-load en bestaande jsdom-tests groen zijn — niet dat de didactiek klopt.

---

## Wat wél goed is (kort)

| Punt | Waarom |
| --- | --- |
| Geen nieuwe Darija-items verzonnen | Chunks, verhaal, geld en script-rondes verwijzen naar bestaande keys (`greet|…`, `stories2|…`, `num|…`). |
| Bestaande Arabische/Latijnse itemteksten ongewijzigd | `tests/check_course.js` vergelijkt met `origin/main` en eist gelijke `ar` en `lat` per voortgangssleutel. |
| `kan` / `pastI` verplaatst zonder keys te breken | Zelfde `id` en dezelfde `w`-rijen; alleen `lv:5`, positie na `verbs1`, en `g:1`. Voortgangssleutel blijft `les-id\|latijn`. |
| Tweede poging op dezelfde tegels + markering | In `runQuiz`: bij fout `firstWrong`, rode tegels, knop “Nog één poging…”. |
| Plaatjes bij ontkenning uitgezet | `pics.js` `find`: bij `niet\|geen\|zonder\|nooit` geen plaatje meer. Suiker-emoji aangepast. |
| Optioneel Arabisch schrift alleen met tegels | Geen tekstveld; Latin als uitspraakhint. |

---

## Bevindingen

Ernst: **hoog** = breekt of holt de oefening/leerlogica substantieel uit · **middel** = plan half gedaan of merkbare regressie · **laag** = cosmetisch of beperkt bereik.

### 1. Alle oefentypes zijn effectief afgeschaft — alles is `build`

- **Bestand:** `app/web/index.html` — functie `makeQ`
- **Zeker / hoog**
- **Wat er mis is:** `makeQ(it, pool, types)` negeert `types` volledig en retourneert altijd `{ type: "build", … }`. In `runQuiz` is de UI voor `read` / `say` / `listen` / `pic` / `type` verwijderd; er is alleen nog een tegelbouwscherm.
- **Gevolg:**
  - Herkennen (Darija zien → betekenis kiezen) is weg.
  - Luisteren met meerkeuze is weg (er blijft dode code: `if (q.type==="listen" && $("ls"))` maar `makeQ` levert nooit `listen`).
  - `practice` bouwt nog steeds `A = set.map(it => makeQ(it, pool, ["read","pic","pic","listen"]))` en daarna een “productie”-ronde — beide ronden zijn identiek: tegels. Het commentaar “eerst herkennen, later zelf produceren” is onwaar.
  - `CLAUDE.md` (Leerlogica) beschrijft nog read/pic/listen/say/build. De code wijkt daar hard van af.
- **Didactiek:** Alleen produceren met tegels is nuttig voor zinnen, maar voor ~53% één-woord-items (telling op de branch: 1585/3007) blijft vaak **één tegel** over. Dan is “Controleer” triviaal: tik de enige knop. Dat traint geen Darija.
- **Oplossing:**
  1. Herstel meerkeuze voor herkennen (`read`/`say`/`listen`) naast `build`, of
  2. Als alles-tegel bewust is: zorg dat **elk** item minstens 2–3 zinvolle afleiders heeft (zie bevinding 2), en geef eenwoord-items een andere taak dan “tik het enige woord”.

### 2. Gerichte afleiders bestaan bijna niet (8 hardcoded keys)

- **Bestand:** `app/web/index.html` — `TILE_CONTRASTS`
- **Zeker / hoog**
- **Wat er mis is:** Alleen deze keys hebben extra tegels:
  - `gneg\|ma kanshrabsh l9ahwa`
  - `market\|3tini kilu d ttmatim`
  - `visit\|jina lbare7`
  - `long\|lbare7 mshit l lb7er m3a ddrari`
  - `gpast\|mshit`, `gpast\|mshina`
  - `kan\|kanktb`, `pastI\|ktebt`
- Voor de overige ~3000 items: `extra = []`. Meerwoordige items hebben dan alleen de juiste tegels in willekeurige volgorde (ordeningstest, geen vormkeuze). Eenwoordige items zonder contrast: één tegel.
- Het plan (fase 2) vroeg om een **regelgebaseerde** generator (persoon, tijd, ontkenning) met fallback naar willekeurige cursustegels. Die generator ontbreekt; de willekeurige fallback uit main is ook weg.
- **Oplossing:** Implementeer de generator uit het plan; houd `TILE_CONTRASTS` alleen als override. Fallback: 1–2 tokens uit `COURSE_TILES` die geen tweede correcte zin vormen.

### 3. Fouten komen niet meer later in de lesronde terug

- **Bestand:** `app/web/index.html` — `runQuiz`
- **Zeker / hoog** (leerlogica)
- **Wat er mis is:** Op main werd na een fout het item later opnieuw ingevoegd via `gapAt(...)`. Op deze branch wordt `gapAt` nergens meer aangeroepen (definitie kan nog bestaan; aanroepen: 0). Er is alleen de onmiddellijke tweede poging op dezelfde tegels.
- **CLAUDE.md:** “Fout gemaakte items komen één keer terug, minstens 5 vragen later…”
- **Oplossing:** Na definitief fout (na herkansing) opnieuw `qs.splice(gapAt(...), 0, makeQ(...))` met dezelfde voortgangssemantiek als main.

### 4. `ctxFor` is zo strikt dat “woord in een zin” vrijwel dood is

- **Bestand:** `app/web/index.html` — `ctxFor`
- **Zeker / middel**
- **Wat er mis is:** Naast de bestaande zinseisen filtert `ctxFor` nu op `x.l === it.l` (zelfde les) én `String(x.en).toLowerCase().includes(meaning)`. Een kort lemma uit les A dat letterlijk in een zin in les B staat, komt niet meer in aanmerking. De `includes(meaning)`-check faalt vaak (lemma “thee” vs zin “Geef me een thee, alsjeblieft”).
- **Doel was:** homografen veiliger maken. Dat is legitiem, maar deze filters zijn te grof.
- **Oplossing:** Filter op betekenisoverlap lichter (gedeeld kernwoord, of blokkeer alleen bekende homograaf-paren), en sta zinnen uit andere lessen toe zoals main.

### 5. Fase 3: `kan`/`pastI` verplaatst — goed; rest van fase 3 ontbreekt of is dun

- **Bestanden:** `app/web/course2.js`, `course6.js`, `index.html` (`practice`)
- **Zeker / middel**
- **Wat klopt:** Verplaatsen naar niveau 5 na `verbs1`, items ongewijzigd, `g:1` gezet. Tests leggen de volgorde vast.
- **Wat ontbreekt t.o.v. het plan:**
  - Uitleg `gpast` is **niet** hersteld (note in `course.js` nog de oude regel met `shrebt` e.d.).
  - Geen kaart “Even herhalen” na herhaalde fouten van hetzelfde patroon.
  - Geen systematische “werkwoorden in zinnen”; alleen `grammarEcho` / `sentenceEcho` in `practice` die **één** eerdere grammaticales-item en **één** langere zin tussendoor mengen — nuttig, maar geen vervanging voor productieve werkwoordszinnen.
- **Oplossing:** Minimaal `gpast`-note in lijn brengen met vormen die de cursus elders al gebruikt (`pastI`, `visit`, `story`). Herhaalkaart pas nadat foutdetectie uit fase 2 betrouwbaar is.

### 6. Fase 4: verhaal, chunks, ryal — veilig qua data, didactisch half

- **Bestand:** `app/web/index.html` — `storyDrill`, `extraDrill`, `CHUNK_KEYS`, `MONEY_KEYS`, `SCRIPT_KEYS`
- **Zeker / middel** (didactiek) · data-integriteit **laag risico**
- **Verhaal:** Toont drie bestaande `stories2`-zinnen, daarna tegelbouw. Geen begripsvragen, geen zinnen-als-tegels ordenen (plan voorstel 8). Acceptabele v1, maar “verhalenmodus” is overclaimed.
- **Chunks:** Bestaande vaste zinnen opnieuw bouwen — goed en veilig.
- **Ryal/dirham:** Herhaalt alleen items uit `num` (`ryal`, `derhem`, …). Geen rekenoefening “mitin ryal → hoeveel dirham?” die het plan noemde. Leerwinst beperkt.
- **Arabisch schrift:** Optioneel in de UI onder Praten. Plan: alleen als Halil lezen als doel kiest. Nu staat de knop standaard zichtbaar voor iedereen. Functioneel oké (tegels + bestaande items); productkeuze onbevestigd.
- **Oplossing:** Begripsvraag uit bestaande NL-betekenissen toevoegen aan het verhaal; ryal-conversie strikt op de regel uit `num` (20 ryal = 1 dirham); script-modus achter een bewuste keuze of later.

### 7. Afleider `kanshrab` bij ontkenning is zwak / mogelijk onnatuurlijk als “juiste positieve vorm”

- **Bestand:** `app/web/index.html` — `TILE_CONTRASTS["gneg|ma kanshrabsh l9ahwa"]`
- **Vermoeden / laag–middel**
- **Wat er mis is:** De hint zegt dat de leerder de ontkennende vorm mist, met afleider `kanshrab`. In de cursus komt de gangbare tegenwoordige ik-vorm elders vaak als `kanshreb` / met `ka-` + stam voor. Zonder native check geen harde taalfout claimen, maar de afleider hoort een **bestaande cursusvorm** te zijn die duidelijk contrasteert. Controleer of `kanshrab` als token voorkomt met de bedoelde betekenis, of kies `kanshreb` / een vorm uit dezelfde les.
- **Oplossing:** Afleider kiezen die letterlijk als Latijnse vorm of token in de course-bestanden staat en het beoogde contrast dekt.

### 8. Tests dekken de regressie niet en leggen de verplaatsing wél vast

- **Bestanden:** `tests/app/test_fase_4.js`, `tests/check_course.js`
- **Zeker / middel** (kwaliteit van de vangnetten)
- **Wat er is:**
  - `test_fase_4.js`: rooktests (script-tegels, verhaaltekst zichtbaar, geldronde toont “ryal”, geen inputvelden). Geen assert op afleiders, herkansing, of non-triviale eenwoord-items.
  - `check_course.js`: waardevolle compatibiliteitstoets (geen verdwenen keys, geen gewijzigde ar/lat) + asserts dat `kan`/`pastI` in niveau 5 staan.
- **Wat ontbreekt:** Geen test die faalt wanneer `makeQ` geen `read`/`listen` meer levert; geen test dat een eenwoord-item ≥2 tegels heeft; geen test dat `gapAt` bij fout opnieuw plant.
- **Geen aanwijzing** dat tests expres zijn verzwakt om een rode suite groen te maken; ze testen simpelweg de nieuwe happy paths. CI-success is daardoor een zwak signaal voor fase 2-kwaliteit.

### 9. Onderzoeksclaim in commit `1cfe73b`

- **Vermoeden / laag**
- Commit noemt “Kim & Webb (2026)” en een DOI. Spreiding/retrieval is inhoudelijk plausibel; de precieze bron is hier niet geverifieerd. Niet blokkerend voor de code, wel: claims in commits bij voorkeur met controleerbare peer-reviewed bron (zoals `CLAUDE.md` vraagt).

### 10. Lege regels in `course6.js` na verplaatsing

- **Bestand:** `app/web/course6.js`
- **Zeker / laag**
- **Wat er mis is:** Waar `kan` en `pastI` stonden, blijven lege regels over. Harmloos voor runtime; rommelig bij latere diffs.
- **Oplossing:** Netjes weghalen in een cosmetische commit.

---

## Darija en voortgang / audio (samenvattend)

| Check | Oordeel |
| --- | --- |
| Nieuwe verzonnen cursuszinnen? | **Nee** in course-bestanden. Extra rondes hergebruiken bestaande keys. |
| Bestaande item-id’s? | **Behouden** (`kan`, `pastI` zelfde id). |
| Bestaande `lat` / `ar`? | **Ongewijzigd** volgens diff en compat-test. |
| Audio-keys (hash van Arabisch)? | **Ongewijzigd** zolang `ar` gelijk blijft. |
| Voortgangssleutels? | **Stabiel** (`id\|lat`). Lesvolgorde van `kan`/`pastI` verandert wél wanneer die lessen in het pad verschijnen — bewust, en door tests vastgelegd. |

---

## Didactiek t.o.v. het plan (fase 2–4)

| Planonderdeel | Status op deze branch |
| --- | --- |
| Gerichte extra tegels (persoon/tijd/ontkenning) | **Vrijwel niet** — 8 handmatige keys. |
| Feedback + tweede poging | **Deels** — UI en herkansing ja; zinvolle “soort fout”-hint alleen bij die 8 keys; anders generieke tekst. |
| Homografen/synoniemen in pools | **Deels** via strengere `ctxFor`; geen algemene optiefilter meer omdat meerkeuze weg is. |
| Plaatjes bij ontkenning | **Gedaan**. |
| `gpast`-uitleg herstellen | **Niet gedaan**. |
| Werkwoorden eerder (`kan`/`pastI`) | **Gedaan**. |
| Grammatica die terugkomt | **Minimal** (echo van één grammar-item). |
| Vaste combinaties | **Dunne herhaalronde** onder Praten. |
| Verhalenmodus | **Dun** (lezen + nabouwen, geen begripstoets). |
| Ryal rekenen | **Niet** — alleen woorden herhalen. |
| Arabisch lezen optioneel | **Aanwezig** als knop; niet als expliciete productkeuze afgeschermd. |

**Kernprobleem:** fase 2 is geïmplementeerd als “alles wordt tegelbouw” zonder de pedagogische ruggengraat (afleiders + herkenningsronde + herplanning van fouten). Daardoor voelt de app strikter “geen typen” (goed) maar oefent ze voor veel items **minder** onderscheidend dan main.

---

## Samenvatting Grok

Geprioriteerd. **Z** = zekere fout/regressie · **V** = vermoeden.

### Eerst oplossen (blokkerend voor “fase 2 is klaar”)

1. **Z / hoog — Bevinding 1:** Herstel een herkenninsronde (meerkeuze of gelijkwaardig) **of** maak eenwoord-items non-triviaal. Nu is `makeQ` altijd `build` en zijn herken/luister/pic verdwenen terwijl `practice` dat nog claimt.
2. **Z / hoog — Bevinding 2:** Vervang de 8-regels-`TILE_CONTRASTS` door een echte afleidersstrategie + fallback. Zonder dit zijn de meeste tegelvragen ordening-only of één knop.
3. **Z / hoog — Bevinding 3:** Breng `gapAt`-herbeoordeling van fouten in de lesronde terug (of documenteer bewust afwijken van `CLAUDE.md` en accepteer de leerlogica-wijziging expliciet).

### Daarna

4. **Z / middel — Bevinding 4:** Versoepel `ctxFor` zodat “woord in een zin” weer werkt zonder homograaf-chaos.
5. **Z / middel — Bevinding 5:** Herstel `gpast`-uitlegtekst; overweeg herhaalkaart pas na punt 1–2.
6. **Z / middel — Bevinding 6:** Verhaal + ryal inhoudelijk aanscherpen (begrip / rekenregel uit `num`); script-modus als bewuste optie behandelen.
7. **Z / middel — Bevinding 8:** Tests toevoegen die falen bij triviale eenwoord-builds en bij ontbrekende herplanning van fouten — anders blijft CI groen terwijl de didactiek hol is.

### Laag / opruimen

8. **V — Bevinding 7:** Afleider `kanshrab` nalopen tegen bestaande tokens.
9. **Z / laag — Bevinding 10:** Lege regels in `course6.js` weg.
10. **V / laag — Bevinding 9:** Onderzoeksclaim in de commit desgewenst verifiëren.

### Oordeel in één zin

De branch is **veilig voor voortgang en audio** en voegt nuttige extra tegeloefeningen onder Praten toe, maar **fase 2 is in de kern niet geslaagd**: door alle vragen tot schrale tegelbouw te reduceren zonder serieuze afleiders is het dagelijkse leren voor een groot deel van de woordenschat zwakker dan op main — dat eerst herstellen vóór merge.
