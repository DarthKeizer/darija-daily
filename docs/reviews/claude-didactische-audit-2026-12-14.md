# Didactische audit Darija Daily

14 december 2026 · Audit door Claude (Opus 5.5) op verzoek van Halil, op basis van main (commit da1c2a5). Er is nog niets gewijzigd; uitvoering wacht op Halils akkoord.

## Samenvatting

Darija Daily heeft een grote, grotendeels bruikbare woordenschat, maar oefent vooral losse woorden. Gesprekken, grammatica en zinsbouw met tegels krijgen te weinig ruimte, en het tabblad Praten vraagt nog om typen.

**Wat ik vond**

- **Omvang klopt:** 17 niveaus, 133 lessen, 3.007 items. 79% van de items is één of twee woorden; maar 31 items (1%) zijn zinnen van zes woorden of meer.
- **De leerlijn breekt na niveau 4.** Niveau 1 tot 4 is een goede basis met alle 13 grammaticalessen. Niveau 5 tot 12 (1.420 items) is vrijwel alleen woordenlijsten, zonder grammatica-uitleg. Niveau 7 is 153 kale werkwoorden; de ik-vormen daarvan staan pas in niveau 17.
- **Gesprekken:** Praten vraagt om typen of inspreken; zonder typen kun je alleen de ene voorgestelde zin overnemen. Lessen die eigenlijk dialogen zijn (familiebezoek, telefoon, restaurant, verhalen) worden als losse items in willekeurige volgorde gevraagd.
- **Tegels:** de tegeloefening kan bij 21% van de items. De twee extra tegels zijn willekeurige woorden en toetsen geen persoon, tijd of ontkenning. Na een fout zie je alleen het goede antwoord, niet wat er mis was. Er telt maar één woordvolgorde.
- **Taal, bevestigd:** 14 Arabische schrijfwijzen staan elk voor twee woorden met een andere uitspraak (نقي is zowel n99i "Maak schoon!" als n9i "Schoon"). Omdat audio aan de Arabische tekst hangt, delen die woorden één geluidsbestand terwijl de uitspraak verschilt. Verder ruim 20 typfouten of inconsistenties tussen schrift en uitspraak, en een onjuiste uitleg van de verleden tijd.
- **Taal, te valideren:** zo'n 60 items vragen het oordeel van een moedertaalspreker: Fusha-achtige woorden (fja2a, shshati2, l2i9la3, idan, 3adatan), noordelijke leenwoorden en termen in de psychiatrieles (l9le9, lkti2ab).
- **Plaatjes:** 38% van de items krijgt een plaatje. Minstens 26 negeren een ontkenning ("bla 7arr = Niet pittig" toont een peper) en een tiental trefwoorden geeft een verkeerd plaatje (suiker toont een zoutvaatje).

**Wat ik aanraad, in deze volgorde**

1. **Fase 0, valideren en herstellen:** je vrouw loopt de lijst in de bijlage door; daarna herstel ik alleen wat bevestigd is. Voortgang blijft behouden.
2. **Fase 1, gesprekken zonder typen:** een Reageer-oefening met bestaande zinsparen, een dialoogmodus voor de bestaande gesprekslessen en Praten met aantikbare antwoorden.
3. **Fase 2, betere tegels:** gerichte extra tegels (verkeerde persoon, tijd, ontkenning) en feedback die de foute tegel aanwijst met één korte regel.
4. **Fase 3, grammatica die terugkomt:** uitleg verleden tijd herstellen, korte herhaallessen in de volgende maandniveaus en werkwoorden in zinnen.
5. **Fase 4, verrijken:** woordcombinaties bij losse woorden, een verhalenmodus en prijzen in ryal.

**Wat ik van jou nodig heb**

- Akkoord op fase 0 en 1 als start, of een andere volgorde.
- Of je vrouw de validatielijst wil doorlopen. De taalcorrecties wachten daarop.
- Of Arabisch schrift lezen een doel is. Nu bouw je zinnen alleen met Latijnse letters; een leesspoor is optioneel.

## Werkwijze en legenda

Alles is gecontroleerd op main (commit da1c2a5) zonder iets te wijzigen. De aantallen komen uit de cursusbestanden zelf.

- **Gelezen:** beide ChatGPT-documenten volledig, CLAUDE.md, docs/CLAUDE-HANDOVER-2026-12.md, app/web/index.html (oefenlogica, lespad, niveautest, Praten), shim.js, pics.js, het audiodeel van app/server.py en alle 133 lessen in course.js tot en met course6.js.
- **Geteld:** de cursusbestanden geladen met Node, in dezelfde volgorde als de browser. `node tools/check.js` geeft 133 lessen, 3.007 items, 0 fouten en 3 meldingen "LET OP".
- **Eigen controles** (losse scripts, niet in de repo): dezelfde Arabische tekst bij verschillende uitspraak, dezelfde Latijnse vorm met verschillende betekenis, Latijn tegen Arabisch schrift, het plaatje per item (met de regels van pics.js), welke woorden in een zin terugkomen, en grammaticale patronen per niveaublok.
- **Niet gedaan:** de audio beluisteren. Die bestanden staan alleen op de server, dus over de klank zeg ik niets.
- **Taaloordeel:** gebaseerd op kennis van Marokkaans Darija en op de cursus zelf (die vaak zichzelf tegenspreekt). Dat vervangt geen moedertaalspreker uit Larache.

| Label | Betekenis |
| --- | --- |
| Bevestigd | Aantoonbaar in de bestanden: een tegenstrijdigheid, typfout of codegedrag. Herstellen is veilig. |
| Waarschijnlijk | Ik verwacht een fout of onnatuurlijke vorm, maar het kan een variant zijn. Eerst laten checken. |
| Valideren | Alleen een moedertaalspreker kan dit beslissen. Niets veranderen zonder haar oordeel. |
| Advies | Geen taalfout, maar een voorstel om beter te leren. |

De ChatGPT-prompt noemt een Raspberry Pi; de app draait op de Debian-server (Minisforum). Voor deze audit maakt dat niet uit.

## Inventaris

De cursus telt 17 niveaus, 133 lessen en 3.007 items. Een item is gemiddeld 1,8 woord lang; 642 items (21%) hebben drie woorden of meer en komen dus in aanmerking voor de tegeloefening.

| Niveau | Naam | Lessen | Items | Grammaticalessen | Woorden per item | Tegelgeschikt |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Basis | 10 | 196 | 4 | 1,53 | 11% |
| 2 | Dagelijks leven | 10 | 199 | 4 | 1,54 | 14% |
| 3 | Echte gesprekken | 8 | 156 | 1 | 2,15 | 26% |
| 4 | Vloeiender praten | 10 | 162 | 4 | 1,96 | 22% |
| 5 | Woordenschat uitbreiden | 10 | 263 | 0 | 1,20 | 6% |
| 6 | Het dagelijks leven in detail | 9 | 190 | 0 | 1,54 | 15% |
| 7 | Werkwoorden in actie | 6 | 153 | 0 | 1,08 | 1% |
| 8 | Eten & drinken | 6 | 150 | 0 | 1,63 | 17% |
| 9 | Huis, kleding & spullen | 6 | 150 | 0 | 1,37 | 10% |
| 10 | Mens & gevoel | 6 | 150 | 0 | 1,72 | 17% |
| 11 | Onderweg, geld & werk | 7 | 182 | 0 | 1,75 | 19% |
| 12 | Tijd, natuur & de wereld | 7 | 182 | 0 | 1,59 | 13% |
| 13 | Echte gesprekken voeren | 7 | 162 | 0 | 2,54 | 45% |
| 14 | Uitdrukkingen & cultuur | 7 | 174 | 0 | 2,39 | 43% |
| 15 | Meningen & abstracte taal | 6 | 156 | 0 | 1,85 | 21% |
| 16 | Een dag in het Darija | 7 | 136 | 0 | 2,98 | 57% |
| 17 | Extra: verdieping | 11 | 246 | 0 | 2,17 | 36% |
| Totaal |  | 133 | 3.007 | 13 | 1,80 | 21% |

Tegelgeschikt betekent drie woorden of meer: alleen dan biedt de app de tegeloefening aan (`makeQ` in index.html).

- **Grammatica:** 13 lessen, allemaal in niveau 1 tot 4: voornaamwoorden (gpron), bezit (gposs), tegenwoordige tijd (gpres), ontkenning (gneg), verleden tijd (gpast), toekomst (gfut), willen/kunnen/moeten (gwant), er is (gkayn), gebiedende wijs (gimp), kont (gkont), mij/hem/haar (gobj), als/toen (gcond) en vergelijken (gcomp). Alleen deze 13 lessen hebben uitleg; de andere 120 niet. CLAUDE.md vraagt minstens één grammaticales per nieuw niveau, maar niveau 5 tot en met 17 heeft er geen.
- **Lange zinnen:** 31 items hebben zes woorden of meer, vooral in niveau 3, 14 en 16.
- **Oefenvormen:** read, pic, listen, say en build worden gevraagd. `type` (zelf typen) staat nog in de code maar wordt nooit gekozen. `hear` (alleen audio) staat niet meer in de code, al noemt CLAUDE.md het nog.
- **Plaatjes:** 1.157 items (38%) krijgen een emoji of eigen svg.
- **Dubbele vormen:** 153 Latijnse vormen staan in meer dan één les (83 met dezelfde betekenis, 70 met een andere). Dat zijn 163 extra herhaalkaarten.
- **Woorden in een zin:** van de 2.339 korte items (één of twee woorden) komen er 277 (12%) letterlijk terug in een zin van vier woorden of meer. Alleen die kan Herhalen als zin oefenen.

Grammatica komt na niveau 4 weinig terug. Hieronder hoe vaak een patroon voorkomt per blok niveaus (geteld met zoekpatronen, dus een grove maat).

| Patroon | Niveau 1–4 | Niveau 5–8 | Niveau 9–12 | Niveau 13–17 |
| --- | --- | --- | --- | --- |
| Tegenwoordige tijd ka- | 75 | 25 | 35 | 101 |
| Ontkenning ma…sh | 38 | 7 | 13 | 45 |
| Toekomst met ghadi | 13 | 2 | 3 | 28 |
| Bezit met dyal | 18 | 4 | 4 | 12 |
| Als/toen (ila, mlli) | 9 | 0 | 1 | 9 |
| Vragen met wash | 6 | 4 | 1 | 12 |
| Verbod ma t…sh | 4 | 2 | 1 | 12 |
| Vroeger: kont/kan + ka- | 3 | 0 | 0 | 6 |
| Items in het blok | 713 | 756 | 664 | 874 |

## Toetsing van de ChatGPT-review

De ChatGPT-review klopt op hoofdlijnen, maar is op drie punten te mild of botst met eerdere keuzes van Halil. De tabel zet elk punt naast wat de repository laat zien.

| ChatGPT-punt | Oordeel | Wat de repository laat zien |
| --- | --- | --- |
| Ongeveer 3.007 items, 133 lessen, 17 niveaus | Klopt | Opnieuw geteld: precies 3.007, 133 en 17. |
| 13 grammaticalessen in de eerste vier niveaus | Klopt, en erger | Niveau 5 tot 17 heeft geen enkele grammaticales of uitleg, terwijl CLAUDE.md er één per niveau vraagt. |
| Verder gaan dan woordenschat (2.1) | Klopt, en erger | 79% van de items is één of twee woorden; 1% is een zin van zes woorden of meer. |
| Antwoorden met tegels, nooit typen (2.2) | Klopt deels | Alle quizvragen zijn al klikvragen en een gekozen tegel kun je terugtikken. Maar tegels kunnen maar bij 21% van de items, de extra tegels zijn willekeurig en de feedback zegt niet wat er mis was. |
| Gesprekken met aantikbare antwoorden (2.3) | Klopt | Praten heeft een tekstveld (index.html, functie `talk`). Zonder typen kun je alleen de ene hint overnemen. De zes scenario's zijn vrije AI-rollenspellen zonder vaste opbouw. |
| Grammatica laten terugkomen (2.4) | Klopt | Zie de tabel in Inventaris. Daarnaast is de uitleg van de verleden tijd onjuist en worden lidwoord, meervoud, aanwijzende woorden en deelwoorden nergens uitgelegd. |
| Luister en zet de gehoorde woorden met tegels; langzamere audio (2.5) | Niet overnemen | Halil wil geen oefeningen die alleen op de computerstem leunen, omdat zijn vrouw uitspraakfouten hoorde. Langzamere audio raakt de afspeelcode, die buiten deze opdracht valt. Luisteren mét tekst in dialogen kan wel. |
| Controlepunten (3) | Nagelopen | Alle 17 punten staan in een eigen hoofdstuk. Twee vermoedens kloppen niet: طبع en تبع zijn twee goede, verschillende werkwoorden, en lk7ba is het gewone woord voor hoest. |
| Leerlijn met 17 doelen (4) | Als kader bruikbaar | De huidige niveaus zijn thematisch (eten zit in niveau 1, 4 en 8; familie in 1, 3 en 10). Ik geef per niveau een kan-doen-doel op basis van wat er echt staat, in plaats van niveaus te hernoemen. |
| Fout antwoord telt niet als beheersing (5) | Klopt grotendeels | Een fout zet de reeks terug en verkort de herhaaltijd. Wel tellen herkennen en zelf kiezen even zwaar, en de niveautest zet hele lesgroepen op beheerst na twee goede meerkeuzevragen. |
| Afbeeldingen zijn heuristisch (6) | Klopt | Concreet gevonden: plaatjes die een ontkenning negeren, plaatjes die op tekst tussen haakjes reageren en verkeerde trefwoorden. |
| Prioriteiten 1 tot 6 (7) | Grotendeels eens | Ik laat de validatie en de gesprekken tegelijk lopen, omdat de gesprekken vooral bestaande zinnen gebruiken. Luisteren met tegels laat ik weg. |
| Nadruk op Larache en Noord-Marokko (1) | Aandachtspunt | Halil koos op 13 december voor algemeen Marokkaans Darija (fu9ash, shnu, ghadi) zonder noordelijke varianten. Ik houd die keuze aan: Larache-punten laat ik valideren, niet herschrijven. Varianten die echt voorkomen blijven staan. |

## Beoordeling per niveau en van het leerpad

De leerlijn gaat op en neer: zinnen en grammatica in niveau 1 tot 4, losse woorden in niveau 5 tot 12, en weer zinnen en gesprekken in niveau 13 tot 17. Wie het pad volgt, oefent acht niveaus en 1.420 items lang vooral losse woorden zonder nieuwe grammatica.

| Niveau | Wat erin staat | Wat je daarna kunt | Belangrijkste hiaat |
| --- | --- | --- | --- |
| 1 Basis | Groeten, over mezelf, vraagwoorden, getallen, café, familie, 4 grammaticalessen | Groeten, jezelf voorstellen, thee bestellen, simpele zinnen met ka- en ma…sh | Groet en antwoord (salamu 3likum, w 3likum salam) worden nooit als paar geoefend. Geld zonder prijzen in ryal. Geen rah/rani. |
| 2 Dagelijks leven | Tijd, de weg, huis, markt, lichaam, gevoel, 4 grammaticalessen | De weg vragen, boodschappen doen, over gisteren en morgen praten | Uitleg verleden tijd klopt niet voor gewone werkwoorden. Het marktgesprek wordt niet als gesprek geoefend. |
| 3 Echte gesprekken | Gebiedende wijs, werk, weer, uitdrukkingen, kinderen, bellen, familiebezoek, langere zinnen | Opdrachten geven, bellen en afspreken, een familiebezoek doorkomen | Bellen en familiebezoek zijn dialogen, maar de app vraagt ze als losse items. |
| 4 Vloeiender praten | kont, mij/hem/haar, als/toen, vergelijken, mening, verhaal, feesten, koken, reizen, hulp | Vertellen wat er gebeurde, vergelijken, een mening geven | Het verhaal wordt in losse zinnen zonder volgorde gevraagd. Lidwoord, meervoud en aanwijzende woorden nog niet uitgelegd. |
| 5 Woordenschat uitbreiden | 60 werkwoorden, bijvoeglijke naamwoorden, kleuren, dieren, stad, keuken, dokter, klok | Veel woorden herkennen | 6% tegelgeschikt. Werkwoorden staan als "Drinken", terwijl shreb "hij dronk" is; alleen de eerste twee items zeggen dat. Je kunt ze nog niet in een zin gebruiken. |
| 6 Dagelijks leven in detail | Mensen, school, natuur, beroepen, klusjes, sport, telefoon, kleine woordjes, reageren | Over mensen, school en vrije tijd praten | De les Reageren is goud voor gesprekken, maar wordt als losse woorden geoefend. |
| 7 Werkwoorden in actie | 153 werkwoorden in zes lessen | 153 werkwoorden herkennen | Zwakste niveau: 1,08 woord per item, 1% tegelgeschikt, geen vervoeging of zin. De ik-vormen staan pas in niveau 17. |
| 8 Eten & drinken | Fruit, kruiden, gerechten, drinken, restaurant, markt 2 | Eten bestellen, op de markt naar prijs en versheid vragen | Restaurant en markt 2 zijn bijna complete gesprekken, maar worden los gevraagd. "sh7al lkilu?" krijgt nergens een antwoord met een prijs. |
| 9 Huis, kleding & spullen | Huis, spullen, kleding, verzorging, vormen, klussen | Spullen en kleding benoemen | 10% tegelgeschikt; weinig handelingen zoals "ik zoek…" of "waar ligt…?". |
| 10 Mens & gevoel | Gezondheid, uiterlijk, karakter, levensloop, familie, gevoelens | Mensen en gevoelens beschrijven | Klinische termen te valideren (l9le9, lkti2ab, ddghet). Typfout m7ref. |
| 11 Onderweg, geld & werk | Auto, reizen, bank, papieren, kantoor, winkelen, hotel | Bank, hotel en papieren regelen | Geld zonder rekenen in ryal. |
| 12 Tijd, natuur & de wereld | Tijd, seizoenen, landen, de zee en Larache, platteland, hoeveelheden, richting | Weer, landen en tijdsuitdrukkingen | Enkele Fusha-achtige woorden (l3asifa, lberd 9ares, kfa, 9aws 9uzah). |
| 13 Echte gesprekken voeren | Vragen, antwoorden, uitnodigen, plannen, vroeger, toekomst, klagen | Uitnodigen, plannen maken, over vroeger en later praten | Sterkste niveau na 4 (45% tegelgeschikt), maar vroeger en toekomst zonder uitleg. Uitnodigen wordt los gevraagd. |
| 14 Uitdrukkingen & cultuur | Religieuze formules, wensen, spreekwoorden, beleefdheid, bruiloft, noordelijke woorden, complimenten | Gelukwensen en beleefdheidsformules | Wensen en hun vaste antwoord (mbruk, llah ybarek fik) worden niet als paar geoefend. Spreekwoorden zonder uitleg wanneer je ze zegt. |
| 15 Meningen & abstracte taal | Verbindingswoorden, frequentie, maatschappij, discussie, denken, problemen | Een mening onderbouwen | Fusha-achtige vormen (idan, 3adatan) en veel abstracte woorden zonder zin. |
| 16 Een dag in het Darija | Ochtend, middag, avond, weekend, kinderen, bellen 2, langere verhalen | Je dag vertellen, een verhaal volgen | Beste materiaal voor verhalen (57% tegelgeschikt), maar het verhaal wordt niet als verhaal getoond. |
| 17 Extra: verdieping | Tegenstellingen, zintuigen, ik-vorm nu en verleden, kapper, vliegveld, apotheek, psychiatrie, vrienden, schoonfamilie, getallen tot 10.000 | Specifieke situaties aan | Allegaartje. De ik-vormen horen bij niveau 5 tot 7; grote getallen horen bij geld. |

**Wat er aan het pad schort**

- **Volgorde van werkwoorden.** De lessen kan en pastI (ik-vorm nu en verleden) staan in niveau 17, de werkwoorden zelf in niveau 5 en 7. Verplaatsen kost geen voortgang, want de sleutel is les-id plus Latijnse vorm. Bestaande leerders zien de verplaatste les dan als eerstvolgende les. Alleen met jouw akkoord.
- **Thema's komen terug zonder opbouw.** Café en eten staan in niveau 1, 4 en 8, de markt in 2 en 8, bellen in 3 en 16, familie in 1, 3, 10 en 17. Dat is een goede spiraal, maar de latere les bouwt niet zichtbaar voort; soms staat dezelfde zin er gewoon nog eens (l7sab 3afak in café en restaurant, fu9ash jitu? in familiebezoek en schoonfamilie).
- **Geen doel per niveau.** Je wilt geen CEFR-labels. Een korte zin per niveau in het lespad ("Na dit niveau kun je…") geeft wel richting. De derde kolom hierboven is daar een eerste versie van.

## Taalkundige controle

De meeste fouten zijn veilig te herstellen door alleen het Arabische schrift of de Nederlandse betekenis aan te passen; de Latijnse vorm (de sleutel voor de voortgang) blijft dan staan. Voor een foute Latijnse vorm komt er een nieuw item bij en wordt het oude uitgezet met `DARIJA_RETIRED_ITEMS` (dat mechanisme bestaat al en is nu leeg).

Let op bij elke wijziging van Arabische tekst: de audio hangt aan die tekst. De nieuwe tekst krijgt de nacht erna vanzelf Habibi-audio (tot dan Mouna). Een echte DODa-opname die precies op de oude tekst matchte, valt dan weg. Dat controleer ik per item op de server voordat ik iets verander.

### Bevestigd: één schrijfwijze voor twee woorden

Veertien keer staat dezelfde Arabische tekst voor twee woorden met een andere uitspraak. Ze delen dus één geluidsbestand, en wie Arabisch leest kan ze niet uit elkaar houden. Bij de meeste lost een shadda (verdubbelingsteken) het op.

| Arabisch nu | Woord 1 (les, niveau) | Woord 2 (les, niveau) | Voorstel |
| --- | --- | --- | --- |
| نقي | n99i, Maak schoon! (house, 2) | n9i, Schoon (adj, 5) | نقّي voor n99i |
| خرج | khrej, Naar buiten gaan (verbs1, 5) | kherrej, Eruit halen (v6, 7) | خرّج voor kherrej, ook bij khrrej zzbel (kitchen, 5) |
| وصل | wsel, Aankomen (verbs2, 5) | wessel, Iemand brengen (v8, 7) | وصّل voor wessel |
| الفران | lferran, Bakkersoven (city, 5; drinks, 8) | lfran, De rem (car, 11) | الفرّان voor lferran |
| كنرجع | kanrejje3, Ik moet overgeven (doctor, 5) | kanrje3, Ik kom terug (kan, 17) | كنرجّع voor kanrejje3 |
| حسن | 7ssen, Beter (body, 2; doctor, 5) | 7essen, Scheren, haar knippen (v5, 7) | حسّن voor 7essen |
| سير | sir, Ga! (gimp, 3) | siyyer, Leiden, beheren (v6, 7) | سيّر voor siyyer |
| دوش | dush, Douche (work, 3) | duwwesh, Douchen (v5, 7) | دوّش voor duwwesh |
| سكن | sken, Wonen (verbs1, 5) | skken, Kalmeren (v8, 7) | سكّن voor skken |
| وقف | w9ef, Staan, stoppen (verbs1, 5) | wo99ef, Iets stoppen (v8, 7) | وقّف voor wo99ef |
| قلب | 9elleb, Zoeken (verbs2, 5) | 9leb, Omdraaien (v8, 7) | قلّب voor 9elleb |
| حمر | 7mer, Rood (colors, 5) | 7emmer, Bakken, bruinen (v5, 7) | حمّر voor 7emmer |
| قطع | 9te3, Oversteken (v3, 7) | 9tte3, Snijden (v5, 7) | قطّع voor 9tte3 |
| بعد | b3d, Na (time, 2) | b3ed, Weggaan (v3, 7) | Geen shadda mogelijk; laten en de audio laten beluisteren |

De vijftiende, الراديو (rradyo, röntgenfoto; rradyu, radio), is geen fout: het is hetzelfde woord met dezelfde klank.

### Bevestigd: schrift en uitspraak passen niet

| Item (les, niveau) | Probleem | Veilige oplossing |
| --- | --- | --- |
| m7ref, محرج, Beschaamd (emotions2, 10) | Latijnse typfout: het woord is m7rej | Nieuw item m7rej, oude uitzetten |
| sebb atay, سكب أتاي (drinks, 8) | Latijn zegt sebb (صب), schrift zegt skeb (سكب) | Schrift naar صب أتاي |
| lkessa, الكاشة, De kassa (shop3, 11) | الكاشة is kasha, een deken | Schrift naar الكيسة of الكاسة (laten kiezen) |
| kann3es, كنعس, Ik slaap (kan, 17) | Er mist een ن; niveau 3 schrijft كننعس | Schrift naar كننعس |
| ki dayra lkhdma dyalek? (inlaws, 17) | Schrift zegt dayr (mannelijk), maar lkhdma is vrouwelijk | Schrift naar كي دايرة الخدمة ديالك؟ |
| bssa77a w rra7a (expr, 3; barber, 17) | Schrift mist het lidwoord: بصحة | Schrift naar بالصحة والراحة |
| sbanyuliya, Spaans (countries, 12; north, 14) | Drie van de vier items schrijven السبليونية (sbelyuniya) | Overal السبنيولية |
| 3iyyet l wa7ed sa7bi (stories2, 16) | الصاحبي: lidwoord plus bezit | Schrift naar لواحد صاحبي |
| lmuqata3a (admin, 11); salina lkhdma (office, 11) | لمقاطعة en لخدمة missen de alef van het lidwoord | المقاطعة, الخدمة |
| hder bshwiya, Zacht praten (v4, 7) | هدر, terwijl de rest van de cursus هضر schrijft | Schrift naar هضر بشوية |
| ssarut dyal lgaraj (tools, 9) | الصاروت, terwijl elders الساروت staat (bewust zo hersteld in de handover) | Schrift naar الساروت |
| sowweb, Repareren (verbs2, 5; tools, 9) | سوب met een gewone s; het woord heeft de nadrukkelijke ص | Schrift naar صوّب |
| 3adatan, عادة, Meestal (freq, 15) | Het schrift mist de uitgang -an; het woord zelf is Fusha | Schrift naar عادةً, plus nieuw item f l3ada |
| djaj, الدجاج (market, 2; farm, 12) | Schrift heeft een lidwoord, Latijn niet | Schrift naar دجاج |
| lmraya (kitchen, 5; things, 9) | Twee spellingen: المراية en المرايا | Eén spelling, je vrouw kiest |

Ook bevestigd, maar alleen in de sleutel (dus laten staan en in nieuwe items goed doen): sh7al lliila? (hotel, 11) met dubbele i; kansken (me, 1) naast katskon (gpres, 1); khrrej zzbel naast kherrej; l7euli (feast, 4; animals, 5) met een "eu" die nergens anders voorkomt. Vijf woorden hebben twee Arabische spellingen: ktar mn (كتر en أكثر), lpaspor en lpomada (ب en پ), l9a (لقا en لقى) en lmraya.

### Bevestigd: spelling buiten de eigen afspraken

- **q in plaats van 9** in acht items: l7ellaq, mtelleq, lmusiqa, lmeqaruniya, ssenduq, lbitaqa lwataniya, lmuqata3a, ssdaq. Het is dezelfde klank.
- **ou en ch** in lmouja (twee keer), lmrouziya en lbrochet. Voor de Spaanse ch gebruikt de cursus consequent tch (lkotchi, lmutchu, sskotch); dat is prima.
- **2 voor hamza** in tien woorden, waaronder l3a2ila (twaalf items), fja2a, mt2ekked, mes2ul, shshati2, lkti2ab, l9ur2an, l2i9la3, f ra2yi en t2di.
- **Niet uitgelegd op de pagina Spelling:** 2 (hamza), q naast 9, de nadrukkelijke medeklinkers (tbe3 تبع volgen tegenover tbe3 طبع printen) en het lidwoord dat zich aanpast (ssu9, ttmatim, nnas). Vier korte regels erbij lossen dit op zonder een sleutel te veranderen.

### Bevestigd: de uitleg van de verleden tijd klopt niet

De les gpast (niveau 2) zegt: plak -it, -iti, -ina, -itu, -aw aan de hij-vorm, "bij de meeste werkwoorden werkt het zo: mshit, shrebt, khdemt". Die uitgangen gelden alleen voor werkwoorden op een klinker (kla, msha, shra). Gewone werkwoorden krijgen -t, -ti, -at, -na, -tu, -u: shrebt, shrebti, shrbat, shrebna, shrebtu, shrbu. De eigen voorbeelden shrebt en khdemt spreken de regel dus al tegen. De tabel toont alleen kla. De holle werkwoorden (shaf wordt shuft, dar wordt dert, ja wordt jit) worden nergens uitgelegd, al staan ze wel in de les pastI (niveau 17).

### Bevestigd: homografen gaan mis in de oefeningen

70 Latijnse vormen hebben in verschillende lessen een andere betekenis. Dat hoort bij een taal, maar de app houdt er geen rekening mee.

- **Verkeerde zin in Herhalen.** De app zoekt een geleerde zin waarin het woord letterlijk voorkomt. Zo krijgt kul (Eet!, café, niveau 1) de zin "konna kanmshiw l lb7er kul sseyf", waarin kul "elke" betekent. Hetzelfde bij hadi (Stil), dar (Draaien) en wakha (Ook al).
- **Twee goede antwoorden.** Meerkeuzeopties worden alleen gefilterd op exact dezelfde Nederlandse tekst. Daardoor kunnen synoniemen uit andere lessen naast elkaar staan: ttebla en ttabla (allebei de tafel), bzzaf en lmutchu (veel), l7ut en lpeskado (vis), kanmshi en ghadi nmshi (ik ga), bla jmil en ma kayn 3lash (graag gedaan).

### Waarschijnlijk: Fusha, letterlijke vertaling of verkeerde betekenis

Dit verwacht ik, maar het moet bevestigd worden. De volledige lijst met vragen staat in de bijlage.

| Item (les, niveau) | Twijfel | Voor te leggen alternatief |
| --- | --- | --- |
| fja2a, Plotseling (story, 4; freq, 15) | Fusha | 3la ghfla |
| shshati2, Het strand (hotel, 11) | Fusha; de cursus heeft zelf lb7er en lplaya | lb7er, lplaya |
| fu9ash l2i9la3? (airport, 17) | Vliegveldtaal in Fusha | fu9ash ghadi ttir ttiyara? |
| ri7la sa3ida, Goede reis (travel2, 11) | Fusha-formule | triq ssalama |
| a7lam sa3ida, Slaap lekker (evening, 16) | Vertaling van "sweet dreams" | tsba7 3la khir (staat al in niveau 1) |
| idan, Dus (conn2, 15) | Fusha | iwa, ya3ni |
| kfa, Genoeg (quant, 12) | Fusha | safi, baraka |
| lberd 9ares; l3asifa (seasons, 12) | Taal van het weerbericht | lberd bzzaf; laten benoemen |
| t3ban, Uitgeput (health3, 10) | Klinkt Levantijns; Marokkaans is 3yyan | 3yyan bzzaf |
| thur inshallah (wishes, 14) | Formule uit het Midden-Oosten | llah yshafik |
| l3a9i9a, Naamfeest baby (life, 10) | Fusha-term | sbu3 |
| l9le9, Onrust, angst (health3, 10) | De cursus gebruikt m9elle9 en t9elle9 zelf voor geïrriteerd | Laten bevestigen, ook in de spreekkamer |
| 3ndi ddghet, Ik heb stress (health3, 10) | Betekent vaak: ik heb hoge bloeddruk | Betekenis aanvullen of contextzin |
| lmard, Ziekteverlof (office, 11) | lmard is ziekte | Betekenis naar "Ziekte" |
| llubya, Sperziebonen (fruit, 8) | Meestal witte bonen (het gerecht loubia) | Betekenis laten bevestigen |
| lmghrfa, De lepel (kitchen, 5) | Vaak de opscheplepel; gewone lepel is m3el9a | Betekenis laten bevestigen |
| 7ssen, Beter (body, 2; doctor, 5) | "Beter" is 7sen, zoals in gcomp; de dubbele s lijkt een typfout | Laten staan, nieuw item als je vrouw dat wil |
| lkuskus (cook, 4; dishes, 8; weekend en stories2, 16) | Latijn is de Franse vorm, het schrift zegt kesksu | Nieuw item seksu of kesksu |

## De 17 controlepunten

Van de 17 punten zijn er 9 inhoudelijk juist maar slecht geschreven of verwarrend gepresenteerd, en geen enkel punt is een harde vertaalfout. Twee vermoedens uit de eerdere bespreking kloppen niet (tbe3 en lk7ba).

| Punt | Wat er staat (les, niveau) | Oordeel | Advies |
| --- | --- | --- | --- |
| 1. lmraya, de spiegel | kitchen (5): المراية; things (9): المرايا; allebei "De spiegel" | Bevestigd: geen vertaalfout. In Darija is lmraya enkelvoud; المرايا lijkt alleen op een Fusha-meervoud. Wel twee spellingen van hetzelfde woord. | Eén spelling, je vrouw kiest. |
| 2. tbe3: طبع tegenover تبع | v3 (7): تبع, Volgen; v6 (7): طبع, Printen | Bevestigd juist: twee verschillende werkwoorden, met t en met nadrukkelijke ṭ. De Latijnse sleutel is gelijk. | Uitleg van ṭ op de pagina Spelling; nooit samen in één vraag. |
| 3. b3d en b3ed | time (2): b3d, Na; v3 (7): b3ed, Weggaan | Bevestigd juist en bewust (ba3d tegenover b3ed). Zelfde schrift, dus één geluidsbestand. | Laten; audio laten beluisteren. |
| 4. n99i en n9i | house (2): n99i, Maak schoon!; ook n99ina ddar en n99i ll3eb (niveau 16); adj (5): n9i, Schoon | Bevestigd juist: gebiedende wijs tegenover bijvoeglijk naamwoord. Schrift gelijk. | Shadda: نقّي en نقّينا. |
| 5. khrej en kherrej | verbs1 (5): khrej, Naar buiten gaan; v6 (7): kherrej, Eruit halen; kitchen (5): khrrej zzbel | Bevestigd juist (grondvorm en verdubbelde vorm). Schrift gelijk; spelling khrrej wijkt af. | Shadda: خرّج. |
| 6. wsel en wessel | verbs2 (5): wsel, Aankomen; v8 (7): wessel, Iemand brengen | Bevestigd juist. Schrift gelijk. | Shadda: وصّل. |
| 7. lferran en lfran | city (5): lferran, Bakkersoven; drinks (8): lferran, De oven, bakkerij; car (11): lfran, De rem | Bevestigd juist: wijkoven tegenover rem (van het Franse frein). Alle drie hetzelfde schrift. "De oven" kan misleiden, want de oven thuis is lfurnu (kitchen, 5). | Shadda: الفرّان; betekenis in drinks: "De wijkoven, bakkerij". |
| 8. kanrejje3 en kanrje3 | doctor (5): Ik moet overgeven; kan (17): Ik kom terug | Bevestigd juist en natuurlijk. Schrift gelijk. | Shadda: كنرجّع. |
| 9. Arabizi 2 | Tien woorden, onder meer l3a2ila (twaalf items), fja2a, lkti2ab, l2i9la3 | Bevestigd: nergens uitgelegd. l3a2ila is gewoon Darija; fja2a, lkti2ab en l2i9la3 zijn Fusha-leenwoorden. | Uitleg op Spelling; de drie Fusha-woorden laten valideren. |
| 10. lk7ba, hoest | doctor (5): lk7ba, kank7ab; pharmacy (17): dwa d lk7ba | Bevestigd juist: الكحبة met k is het gewone woord. Het grove woord is 9a7ba (قحبة), met een andere medeklinker en klinker. | Laten. Je vrouw luistert of de audio een duidelijke k heeft. |
| 11. kul 3otla fiha khir | proverbs (14): Elk oponthoud heeft zijn goede kant | Juiste betekenis. Ik ken het spreekwoord vooral als kul t3tila fiha khir. Elders betekent l3otla vakantie (work, 3; stories2, 16). | Valideren welke vorm zij kent; korte uitleg bij het item. |
| 12. 7taj | v6 (7): Nodig hebben; health3 (10) en psych (17): ila 7tajiti | Juist en natuurlijk Darija; khassni is in het dagelijks leven vaker. | Contextzin met khassni ernaast. |
| 13. lm9abla | manners (14): De ontvangst, gastvrijheid | Waarschijnlijk juist (9abel = gasten ontvangen), maar het woord betekent ook wedstrijd of gesprek. | Contextzin; valideren. |
| 14. 3adatan en 3la l3ada | freq (15): 3adatan, عادة, Meestal | Bevestigd: schrift past niet bij de uitspraak en het woord is Fusha. 3la l3ada en f l3ada ontbreken. | Schrift naar عادةً, nieuw item f l3ada of 3la l3ada. |
| 15. Kapper | v5 (7): 7essen, Scheren, haar knippen; barber (17): bghit n7essen, bghit n9ess sh3ri, sewwi ll7ya, 7essen ll7ya | Waarschijnlijk juist: 7essen is knippen of scheren bij de kapper, n9ess is korter maken. Het verschil tussen sewwi ll7ya (trimmen) en 7essen ll7ya (scheren) moet bevestigd. | Valideren; in het Nederlands "(bij de kapper)" toevoegen. |
| 16. Spaanse leenwoorden | north (14): lkosina, lfamilya, lbokadiyu, lkotchi, lpeskado, lkotchara, lmutchu; lplaya ook in city (5) en hotel (11) | Valideren. lplaya is breed bekend. lkotchi als "auto" en lmutchu met lidwoord betwijfel ik. Bij de rest is de vraag wie het zegt (ouderen, Larache, Tetouan). | Per woord laten beoordelen: zegt zij het, en zeggen jongeren het? |
| 17. ttebla en ttabla | house (2), chores (6), resto (8): ttebla of tebla; things (9): ttabla, "De tafel (northern)"; north (14): ttabla | Waarschijnlijk allebei in gebruik. Risico: twee goede antwoorden in dezelfde meerkeuzevraag. | ttabla alleen als noordelijke variant; nooit samen in één vraag. |

## Beoordeling van de oefenvormen en de leerlus

De leerlus zelf is goed onderbouwd: ophalen uit het geheugen, gespreide herhaling, oude woorden ertussen en fouten later terug. Het zwakke punt is wat er wordt opgehaald: bijna altijd een los woord, in een meerkeuzevraag, zonder uitleg na een fout.

| Oefenvorm | Wat de leerder doet | Wat het traint | Sterk | Zwak |
| --- | --- | --- | --- | --- |
| read | Ziet Latijn en Arabisch, hoort de audio, kiest de Nederlandse betekenis uit vier | Herkennen | Snel, met klank erbij | Alleen herkennen; de foute opties zijn willekeurig |
| pic | Ziet Darija, kiest het plaatje uit vier | Woord koppelen aan beeld | Werkt goed bij concrete woorden | Een verkeerd plaatje traint een verkeerde koppeling (zie Plaatjes) |
| listen | Hoort de audio, kiest de Darija-tekst uit vier | Klank koppelen aan schrift | Tekst blijft zichtbaar, dus past bij jouw regel | Leunt op de computerstem; bij de veertien gedeelde audiobestanden hoort de leerder soms het verkeerde woord |
| say | Ziet Nederlands en soms een plaatje, kiest het Darija uit vier | Herkennen van de Darija-vorm | Goede richting: van Nederlands naar Darija | Telt als produceren, maar is herkennen |
| build | Ziet Nederlands, tikt Darija-tegels in volgorde | Zinsbouw en woordvolgorde | De enige echte productie; een gekozen tegel kun je terugtikken | Alleen bij drie woorden of meer (21%); twee willekeurige extra tegels; maar één volgorde goed; na een fout komt het woord terug als meerkeuzevraag, niet als tegelvraag |
| Woord in een zin | Een geleerd los woord wordt in een geleerde zin gebouwd | Woord in context | Goed idee | Kan bij 12% van de korte woorden; kiest soms een zin met een andere betekenis |

**Wat goed gaat**

- Een lesronde vraagt 8 nieuwe items twee keer (eerst herkennen, dan zelf kiezen of bouwen) en mengt er 3 of 4 zwakke oude items tussen. Een fout komt minstens vijf vragen later terug, nooit naast een vraag over hetzelfde woord.
- Herhalen kiest de items met de laagste kans op onthouden. Sterke items krijgen vaker een tegelvraag.
- Alle quizvragen zijn klikvragen; `type` (zelf typen) wordt nooit gekozen.
- In grammaticalessen komen de foute opties uit dezelfde les, dus uit andere vervoegingen. Dat is toevallig precies goed: de leerder moet de juiste vorm onderscheiden.

**Wat beter moet**

- **Praten vraagt om typen.** Het tekstveld in `talk()` is de enige manier om te antwoorden, naast inspreken (alleen via https) en het overnemen van de ene hint. Bovendien maakt de AI de zinnen en verbeteringen zelf; niemand heeft die gecontroleerd.
- **Geen dialogen.** De lessen familiebezoek, bellen, restaurant, markt, uitnodigen, schoonfamilie en verhalen zijn gesprekken of verhalen, maar de app vraagt elke zin los en in willekeurige volgorde. Wat iemand zegt en wat je terugzegt, komt nooit samen.
- **Feedback is alleen het goede antwoord.** Na een fout toont de app "Juiste antwoord: …" met de vertaling. Hij zegt niet welke tegel fout stond of waarom. In een computerstudie gaf uitleg plus het aanwijzen van de fout de meeste zelfcorrecties (Heift 2004).
- **Maar één woordvolgorde telt.** De controle vergelijkt letterlijk met de Latijnse vorm. "ghedda 3ndna l3sha" (invite, 13) is goed; "3ndna l3sha ghedda" is ook gewoon Darija maar wordt fout gerekend.
- **Beheerst is snel bereikt.** Twee goede antwoorden op rij is beheerst (b ≥ 2), ook als dat een herkenvraag en een meerkeuzevraag waren. De niveautest zet hele lesgroepen op beheerst na twee goede meerkeuzevragen; dat corrigeert zich binnen tien dagen, maar blaast de teller Woorden en de onderwerpen voor Praten tijdelijk op.
- **Grammatica komt niet terug.** De uitleg staat alleen bovenaan de grammaticales. Hij verschijnt niet in de feedback en niet in latere niveaus.
- **Arabisch schrift wordt niet geoefend.** Het schrift staat overal naast het Latijn, maar je kunt elke vraag met alleen het Latijn oplossen en de tegels zijn alleen Latijn. Als lezen een doel is, is er een apart spoor nodig.

### Plaatjes

pics.js kiest een plaatje op het eerste trefwoord dat in de Nederlandse betekenis staat, ook tussen haakjes en ook na "niet" of "zonder". Daardoor gaan drie dingen mis; omdat de oefening pic het plaatje als antwoord gebruikt, leert de leerder de fout aan.

| Soort fout | Voorbeelden (les) | Aantal |
| --- | --- | --- |
| Ontkenning genegeerd | bla 7arr, Niet pittig: peper (resto); ma tbkish, Niet huilen: huilend gezicht (kids2); ma kanshrabsh l9ahwa, Ik drink geen koffie: koffie (gneg) | 26 |
| Tekst tussen haakjes | ki dayr?, Hoe gaat het? (tegen een man): man (greet) | 32 |
| Verkeerd trefwoord | bla sukkar, Zonder suiker: zoutvaatje (café); djaja, De kip: kippenpoot (animals); bas, Kussen: bed (v3); khfif, Licht (gewicht) en byed, Licht van huid: gloeilamp; l7zam, De riem: broek; sskotch, Plakband: pleister; ttriku, De trui: bol wol; rras, Het hoofd: smiley; dwa d lkersh, Middel voor de buik: zwangere vrouw | ongeveer 12 trefwoorden |

## Voorstellen voor betere oefeningen

Veertien voorstellen, allemaal met tikken en zonder typen. De eerste vijf leveren de meeste leerwinst op, omdat ze bestaand materiaal eindelijk als gesprek en als zin laten oefenen. Zinnen met een sterretje (\*) staan nog niet in de cursus en moeten eerst langs je vrouw.

### 1. Reageer: het vaste antwoord op wat iemand zegt

- **Waarom:** groeten en wensen hebben een vast antwoord. De cursus heeft die paren al, maar vraagt ze los: je weet wat mbruk betekent, maar oefent nooit wat je terugzegt. Zulke routines zijn goed aan te leren, ook met computeroefeningen (Yousefi en Nassaji 2019; Bardovi-Harlig 2012).
- **Opdracht:** "Je tante zegt: mbruk ddar jdida! Wat zeg je terug?"
- **Opties:** llah ybarek fik (goed) · bla jmil · llah yselmek · bssa77a w rra7a
- **Feedback bij bla jmil:** "bla jmil zeg je na shukran. Op mbruk zeg je llah ybarek fik."
- **Bestaande paren:** salamu 3likum en w 3likum salam; labas? en labas, l7amdulillah; shukran en bla jmil; mbruk en llah ybarek fik; 3la slamtek en llah yselmek; tsba7 3la khir en w nta mn ahlu; kif dayrin kamlin? en kulshi bikhir.
- **Wat het vraagt:** een klein bestand met paren dat naar bestaande items verwijst, en een eigen voortgangssleutel per paar. Bestaande sleutels blijven onaangeroerd.

### 2. Dialoogmodus voor de gesprekslessen

- **Waarom:** café, familiebezoek, bellen, restaurant, markt 2, uitnodigen, schoonfamilie en bellen 2 zijn gesprekken. Alleen in volgorde leer je wat op wat volgt.
- **Hoe:** het gesprek staat als chat in vaste volgorde, met tekst en audio. Ronde 1: bij jouw beurt kies je de passende zin uit drie. Ronde 2: je bouwt jouw zinnen met tegels. Ronde 3: de ander zegt iets onverwachts ("geen tafel vrij") en jij kiest de reactie.
- **Voorbeeld (restaurant, niveau 8):** de ober vraagt \*shnu bghiti takul? (Wat wil je eten?). Opties: shnu katnse7ni? (goed) · l7sab 3afak · nrj3u inshallah.
- **Feedback bij l7sab 3afak:** "De rekening vraag je aan het eind. Nu vraagt de ober wat je wilt eten."
- **Wat het vraagt:** per gesprek een lijst beurten die naar bestaande items verwijst, plus een paar nieuwe zinnen voor de gesprekspartner. Een volledig uitgewerkt gesprek staat in het volgende hoofdstuk.

### 3. Praten zonder typen

- **Waarom:** jouw hoofdregel. Nu is het tekstveld de enige echte manier om te antwoorden.
- **Hoe:** het tekstveld verdwijnt. Bij elke beurt geeft de gesprekspartner drie antwoordopties (één passend, twee met een duidelijke fout) en de tegels van het passende antwoord. Je kiest of bouwt; daarna reageert de AI op jouw keuze.
- **Voorbeeld (taxi):** chauffeur: \*fin ghadi? Opties: bghit nmshi l lb7er (goed) · bghiti tmshi l lb7er · w9ef hna 3afak.
- **Feedback bij bghiti:** "bghiti is jij wilt. Over jezelf zeg je bghit."
- **Let op:** de AI-zinnen zijn niet gecontroleerd. Daarom eerst de vaste gesprekken van voorstel 2, en Praten pas daarna. Het blijft gratis (dezelfde Gemini-sleutel).

### 4. Gerichte extra tegels

- **Waarom:** nu zijn de twee extra tegels willekeurige woorden. Een goede extra tegel verschilt op één punt van een goede tegel en toetst dus iets.
- **Hoe:** extra tegels uit een vaste lijst van verwarringen: persoon (kan-, kat-, kay-), tijd (ka-, verleden, ghadi), ontkenning (ma…sh), bezit (dyali, dyalek, dyalu, dyalha), voorzetsel (f, l, mn, m3a) en geslacht (kbir, kbira). Alleen vormen die al in de cursus staan, zodat de app geen woorden verzint. Een extra tegel mag nooit ook een goede zin opleveren.

| Opdracht | Tegels | Goed | Wat de extra tegels toetsen |
| --- | --- | --- | --- |
| Ik drink geen koffie. | ma · kanshrabsh · l9ahwa · kanshreb · katshrabsh | ma kanshrabsh l9ahwa | kanshreb: ontkenning vergeten; katshrabsh: jij in plaats van ik |
| Wij gingen naar zee. | mshina · l · lb7er · mshit · ghadi | mshina l lb7er | mshit: ik in plaats van wij; ghadi: toekomst in plaats van verleden |
| Geef me een kilo tomaten. | 3tini · kilu · d · ttmatim · 3tih · juj | 3tini kilu d ttmatim | 3tih: geef hem; juj: twee in plaats van een |

### 5. Feedback die de fout aanwijst, met een tweede poging

- **Hoe:** na Controleer kleurt de app de tegels die fout staan of niet in de zin horen. Eronder staat één regel uitleg bij het soort fout. Je probeert het één keer opnieuw met dezelfde tegels; pas daarna komt het goede antwoord. Andere goede volgordes tellen mee (tijdwoorden als ghedda, daba en lbare7 mogen vooraan of achteraan).
- **Voorbeeld:** bij "Ik drink geen koffie" tikt de leerder kanshreb l9ahwa. kanshreb kleurt rood en er staat: "Ontkennen doe je met ma ervoor en -sh erachter: ma kanshrabsh."
- **Waarom:** uitleg plus het aanwijzen van de fout gaf in een computerstudie de meeste zelfcorrecties (Heift 2004); corrigerende feedback werkt ook op langere termijn (Li 2010).
- **Hangt samen met 4:** elke extra tegel draagt het soort fout mee, zodat de app weet welke uitleg erbij hoort.

### 6. Werkwoorden in zinnen

- **Waarom:** 213 werkwoorden (60 in niveau 5, 153 in niveau 7) staan als kaal woordenboekwoord. Je kunt ze pas in niveau 17 vervoegen.
- **Hoe:** per veelgebruikt werkwoord drie korte zinnen als nieuwe items: ik nu, ik verleden, en met ghadi. De lessen kan en pastI verhuizen naar direct na niveau 7 (geen voortgangsverlies; alleen met jouw akkoord).
- **Voorbeeld:** "Ik kocht brood." Tegels: shrit · lkhobz · kanshri · shra. Goed: shrit lkhobz. kanshri toetst de tijd, shra de persoon (hij).

### 7. Vaste combinaties bij losse woorden

- **Waarom:** 88% van de korte woorden komt nergens in een zin terug. Vaste combinaties leer je als geheel en gebruik je direct (Boers en Lindstromberg 2012).
- **Hoe:** veelgebruikte losse woorden krijgen één combinatie in een vast kader: 3tini … 3afak, fin …?, ma kaynsh …, bghit …, wash 3ndek …?
- **Voorbeeld:** "Vraag om een vork." Tegels: 3tini · lfershita · 3afak · 3tih · bghiti. Goed: \*3tini lfershita 3afak. 3tih toetst aan wie, bghiti de persoon.

### 8. Verhalenmodus

- **Hoe:** verhalen (story, niveau 4; long, niveau 3; stories2 en de dagdelen van niveau 16) staan in volgorde, met tekst en audio. Dan drie begripsvragen. Dan twee zinnen nabouwen met tegels. Tot slot zet je de zinnen zelf in de goede volgorde, met hele zinnen als tegels.
- **Voorbeeld (stories2):** na "kont ghadi l lkhdma mlli tkhssrat ttomobil" vraagt de app: "Wat ging er kapot?" Opties: de auto (goed) · de telefoon · de taxi.

### 9. Grammatica die terugkomt

- **Hoe:** (a) de uitleg van gpast herstellen, alleen tekst. (b) Een kaart "Even herhalen" met één regel en drie contrastvragen, die verschijnt na twee keer dezelfde soort fout. (c) Elke maand één grammaticales in het nieuwe niveau, in deze volgorde: verleden tijd van gewone, holle en zwakke werkwoorden; lidwoord en zonneletters; meervoud; aanwijzende woorden (had, hada, hadi, hadu, hadak, hadik); deelwoorden (baghi, 3aref, sakn, ghadi); getal met zelfstandig naamwoord; rah en rani; lli.
- **Voorbeeld:** "Zij (meer mensen) dronken thee." Tegels: shrbu · atay · shrbat · shrebna. Goed: shrbu atay. Bij shrbat: "shrbat is één vrouw. Meer mensen: shrbu."

### 10. Prijzen in ryal

- **Waarom:** de cursus zegt dat 20 ryal een dirham is (num, niveau 1), maar oefent nooit een prijs.
- **Voorbeeld:** "De verkoper zegt: mitin ryal. Hoeveel dirham is dat?" Opties: 10 (goed) · 200 · 20 · 2. Feedback: "200 ryal gedeeld door 20 is 10 dirham."
- **Eerst valideren:** hoe men in Larache prijzen noemt, voordat dit gebouwd wordt.

### 11. Homografen en synoniemen veilig maken

- **Hoe:** bekende homografen (kul, hadi, dar, wakha, 7tta, sh7al, 3iyyet, tbe3, 9bel) krijgen geen automatische zin meer, tenzij de betekenis klopt. Meerkeuzeopties worden ook gefilterd op de betekenis zonder haakjes en op een korte lijst synoniemen (ttebla en ttabla, bzzaf en lmutchu, l7ut en lpeskado, kanmshi en ghadi nmshi, bla jmil en ma kayn 3lash).

### 12. Plaatjes die kloppen

- **Hoe:** tekst tussen haakjes telt niet mee; geen plaatje als de betekenis niet, geen, zonder of nooit bevat; de verkeerde trefwoorden aanpassen of schrappen (suiker krijgt een eigen svg van een Marokkaans suikerbrood, de kip als dier krijgt een kip). De oefening pic alleen bij concrete dingen.

### 13. Spellingpagina aanvullen

- **Vier regels erbij:** 2 is de korte stop (l3a2ila); q en 9 zijn dezelfde klank; ṭ, ṣ en ḍ zijn zware klanken die je in het Latijn niet ziet (تبع volgen, طبع printen); het lidwoord smelt samen met onder meer t, d, s, sh, z, r en n (ssu9, ttmatim, nnas).

### 14. Arabisch lezen (optioneel)

- **Hoe:** een aparte modus waarin vragen en tegels alleen Arabisch schrift tonen, te beginnen met korte woorden uit niveau 1. Alleen als jij lezen als doel wilt.

## Voorbeelden: zinsbouw en gesprekken met tegels

Drie uitgewerkte voorbeelden laten zien hoe het in de app zou lopen. Ze gebruiken bijna alleen zinnen die al in de cursus staan; nieuwe zinnen hebben een sterretje.

### Zinsbouw in drie stappen

De zin is "bghit nt3llem ddarija bash nhder m3a l3a2ila" (Ik wil Darija leren om met de familie te praten; long, niveau 3). Elke stap komt bij een volgende herhaling, zodat de hulp langzaam afneemt.

1. **Kiezen.** Opdracht: "Hoe zeg je: Ik wil Darija leren om met de familie te praten?" Opties: bghit nt3llem ddarija bash nhder m3a l3a2ila (goed) · bghiti tt3llem ddarija bash thder m3a l3a2ila · bghit nt3llem ddarija w nhder m3a l3a2ila. Bij de tweede: "Dat is de jij-vorm." Bij de derde: "w is en; om te is bash."
2. **Tegels met hulp.** De eerste helft staat er al. Tegels: bash · nhder · m3a · l3a2ila · thder · mn. Goed: bash nhder m3a l3a2ila. thder toetst de persoon, mn het voorzetsel (mn is van, m3a is met).
3. **Tegels zonder hulp.** Alle tegels door elkaar, met bghiti en w als extra tegels. Een fout kleurt rood, met één regel uitleg en één nieuwe poging.

### Gesprek: op familiebezoek (niveau 3)

De tante praat, de leerder kiest of bouwt. Alle zinnen van de leerder staan al in de lessen greet, react of visit.

| Wie | Darija | Nederlands | Taak van de leerder |
| --- | --- | --- | --- |
| Tante | mr7ba bikum, tfeddlu | Welkom, kom binnen | Luisteren en lezen |
| Jij | salamu 3likum | Hallo | Kiezen uit: salamu 3likum · bslama · bla jmil |
| Tante | kif dayrin kamlin? | Hoe gaat het met iedereen? | Luisteren en lezen |
| Jij | kulshi bikhir, l7amdulillah | Met iedereen goed | Tegels: kulshi · bikhir · l7amdulillah, extra: labas? · mbruk |
| Tante | bghiti atay? | Wil je thee? | Luisteren en lezen |
| Jij | iyeh, 3afak | Ja, graag | Kiezen uit: iyeh, 3afak · ma 3lish · bslama |
| Tante | zid kul | Eet nog wat | Luisteren en lezen |
| Jij | shb3t, llah ykhlef | Ik zit vol, dank je | Tegels: shb3t · llah · ykhlef, extra: ji3an · kul |
| Tante | fu9ash jitu? | Wanneer zijn jullie gekomen? | Luisteren en lezen |
| Jij | jina lbare7 | We zijn gisteren gekomen | Tegels: jina · lbare7, extra: jit · ghedda |
| Jij, bij weggaan | nwliw njiw | We komen weer | Kiezen uit: nwliw njiw · mr7ba bikum · tfeddlu |

Feedback bij een fout, bijvoorbeeld bslama in de tweede beurt: "bslama zeg je bij weggaan. Bij binnenkomst zeg je salamu 3likum." Bij jit: "jit is ik kwam. Jullie kwamen samen: jina." Bij mr7ba bikum: "Dat zegt de gastvrouw. Jij zegt bij weggaan nwliw njiw."

### Gesprek: op de markt (niveau 2 en 8)

| Wie | Darija | Nederlands | Taak van de leerder |
| --- | --- | --- | --- |
| Jij | 3tini kilu d ttmatim | Geef me een kilo tomaten | Tegels: 3tini · kilu · d · ttmatim, extra: 3tih · juj |
| Verkoper | shi 7aja khra? | Nog iets anders? | Luisteren en lezen |
| Jij | safi, hadshi | Dat was het | Kiezen uit: safi, hadshi · shi 7aja khra? · akher tamen? |
| Jij | sh7al lkilu? | Hoeveel per kilo? | Kiezen uit: sh7al lkilu? · 3tini juj kilu · hada tri? |
| Verkoper | \*mitin ryal | Tweehonderd ryal | Rekenvraag: hoeveel dirham? (alleen na validatie) |
| Jij | ghali bzzaf, n9es shwiya | Heel duur, doe er wat vanaf | Tegels: ghali · bzzaf · n9es · shwiya, extra: rkhis · zid |
| Jij, bij weggaan | llah yrbe7 | God geve winst | Kiezen uit: llah yrbe7 · bse77tek · mbruk |

Bij rkhis: "rkhis is goedkoop. Je klaagt dat het duur is: ghali." Bij zid: "zid is erbij doen. Korting vraag je met n9es."

## Geprioriteerd stappenplan

Ik stel vijf fasen voor, elk als eigen pull request die jij reviewt. Fase 0a en fase 1 kunnen direct na jouw akkoord beginnen; de rest volgt op volgorde van leerwinst.

| Fase | Wat | Leerwinst | Inspanning | Hangt af van |
| --- | --- | --- | --- | --- |
| 0a | Bevestigde correcties: 13 keer shadda, de schriftfouten uit de tabel, uitleg gpast, vier regels op de pagina Spelling | Middel: juiste audio en uitleg | Klein | Jij checkt met één opdracht op de server welke items een echte DODa-opname hebben |
| 0b | Validatielijst (bijlage) door je vrouw, daarna de goedgekeurde correcties en nieuwe items | Middel | Klein voor mij, een uur of twee voor haar | Haar oordeel |
| 1 | Gesprekken zonder typen: Reageer (voorstel 1), dialoogmodus voor familiebezoek, restaurant en markt (2), Praten met aantikbare antwoorden (3) | Hoog | Middel | Nieuwe zinnen van de gesprekspartner gevalideerd |
| 2 | Betere tegels: gerichte extra tegels (4), feedback met aanwijzen en tweede poging (5), vrije plek voor tijdwoorden, homografen en synoniemen (11), plaatjes (12) | Hoog | Middel | Niets |
| 3 | Grammatica en werkwoorden: kaart Even herhalen (9), werkwoorden in zinnen (6), kan en pastI naar voren, elke maand een grammaticales | Hoog op termijn | Middel tot groot | Jouw akkoord op het verplaatsen; validatie van nieuwe zinnen |
| 4 | Verrijken: vaste combinaties (7), verhalenmodus (8), ryal (10), eventueel Arabisch lezen (14) | Middel | Groot (vooral inhoud) | Validatie; jouw keuze over lezen |

> **ChatGPT-advies:** **Fase 2 — gerichte tegels en betrouwbare feedback**
>
> **Wat klopt — zeker uit main:** de code bevestigt het probleem dat deze fase wil oplossen. In `app/web/index.html` wordt `build` alleen gekozen bij zinnen van minstens drie woorden; `makeQ` haalt de twee extra tegels willekeurig uit andere antwoorden. De tegeloefening vergelijkt één vaste volgorde met het doel. Bij een fout verschijnt het volledige goede antwoord; de latere herkansing is een nieuwe lees- of vertaalvraag, niet een tweede poging met dezelfde tegels. Goede startvoorbeelden staan al in de cursus: `gneg|ma kanshrabsh l9ahwa` (“Ik drink geen koffie”), `market|3tini kilu d ttmatim` (“Geef me een kilo tomaten”) en de zinnen in `stories2` (niveau 16).
>
> **Wat ontbreekt — zeker:** de harde productregel geldt voor alle antwoordvormen, niet alleen voor `build`. Op main tonen `read`, `say`, `pic` en `listen` antwoordknoppen; de vaste dialogen beginnen met antwoordkeuzes als `dialoog(..., false, ...)` en bieden tegels pas in een volgende ronde. Er staat ook nog een `type`-tak in de quizcode, al wordt die niet gekozen door de huidige lesronde. Een luistervraag waarvan de prompt alleen een luidsprekerknop toont, hangt af van audio; toon daarom ook de zin als tekst of haal die vraagvorm weg. De tegeldistractors hebben bovendien geen vastgelegde reden, zodat de feedback niet betrouwbaar kan afleiden of iemand persoon, tijd, ontkenning of woordvolgorde miste.
>
> **Wat ik anders zou doen en in welke volgorde:**
>
> 1. Maak eerst één acceptatieregel voor elk scherm: het antwoord wordt uitsluitend opgebouwd door Darija-woordtegels in de juiste volgorde aan te tikken. Dat geldt ook voor éénwoordvragen, gesprekken en vragen met een plaatje. Toon bij audio altijd de tekst; schakel audio niet in als enige vraaginhoud.
> 2. Begin met een kleine, vaste bank bij bestaande zinnen: bewaar per zin de goede tegels en alleen distractors met een expliciet foutlabel en een korte uitleg. Laat de bank voor `gneg|ma kanshrabsh l9ahwa` bijvoorbeeld uitsluitend een contrast aanbieden dat uit de bestaande uitleg en vormen van `gneg` volgt. Leid geen nieuwe Darija-zin af uit losse woorden. Als een bank een tweede antwoord met dezelfde betekenis kan vormen, accepteer beide expliciet of gebruik die distractor niet.
> 3. Maak van feedback een aparte stap: laat de eerste fout gemarkeerd zien, geef één regel over precies het gelabelde contrast en laat dezelfde tegelbank één keer opnieuw proberen. Bewaar “goed in één keer” voor de bestaande voortgangs-/SRS-beoordeling; noteer “na uitleg hersteld” apart, zodat de tweede poging de eerste fout niet uitwist en ook niet als een tweede woordpoging telt. De huidige automatische herkansing moet dan niet daarnaast nog als dubbele herkansing verschijnen.
> 4. Behandel homografen en synoniemen vóór uitbreiding van de distractorbibliotheek. Bij twijfel over de betekenis in context is een item tijdelijk ongeschikt voor die vraag; laat de app niet automatisch kiezen tussen twee mogelijke goede antwoorden.
> 5. Pak de beeldregels los van de grammaticale tegelbank aan. De huidige afbeeldingszoeker kijkt naar woorden in de Nederlandse betekenis en houdt geen rekening met ontkenning: `resto|bla 7arr` kan daardoor de chili-afbeelding krijgen. Ook krijgt `cafe|sukkar` nu de zout-emoji. Dit zijn controleerbare fouten; gebruik afbeeldingen alleen naast de tekst en laat ze nooit de enige aanwijzing zijn.
>
> **Vermoeden, dus niet automatisch aannemen:** de voorgestelde vrije plaats voor `daba`, `lbare7` of `ghedda` kan nuttig zijn, maar de code of een Nederlandse vertaling bewijst niet dat iedere nieuwe woordvolgorde dezelfde natuurlijke Darija oplevert. Houd voorlopig de bestaande volgorde aan. Voeg alleen een extra volgorde toe als die al als dezelfde betekenis in bestaand lesmateriaal staat; voeg geen generieke “tijdwoorden mogen overal”-regel toe.

> **ChatGPT-advies:** **Fase 3 — grammatica en werkwoorden**
>
> **Wat klopt — zeker uit main:** de spreiding is een echt leerlijnprobleem: de grammatica-uitleg staat vroeg, terwijl `verbs1` (niveau 5), `v3`–`v8` (niveau 7) en de ik-vormen `kan` en `pastI` (niveau 17) ver uit elkaar staan. Het lesmateriaal bevat al een bruikbare brug zonder nieuwe woordlijst: `verbs1|kteb` (“schrijven / hij schreef”), `kan|kanktb` (“ik schrijf”) en `pastI|ktebt` (“ik schreef”); hetzelfde patroon is zichtbaar bij `9ra`, `kan9ra` en `9rit`. Herhalen bij een terugkerend fouttype is didactisch een redelijke richting.
>
> **Wat ontbreekt — zeker:** de actie “uitleg van `gpast` herstellen” is achterhaald ten opzichte van main. De huidige les `gpast` legt al gewone medeklinkerwerkwoorden uit met `shrebt`, `shrebti`, `shrbat`, `shrebna`, `shrebtu`, `shrbu`; werkwoorden op een klinker met `klit`, `mshina`, `mshaw`; en noemt ook `shaf → shuft`, `9al → 9elt` en `ja → jit`. Dat bewijst dat de uitleg nu aanwezig is, niet dat elke taalvorm opnieuw door een moedertaalspreker is bevestigd. Neem de oude “reparatie” daarom niet nog eens als gepland werk op.
>
> De voorgestelde maandelijkse grammatica en drie nieuwe zinnen voor elk werkwoord zijn te groot en afhankelijk van nieuwe taalinhoud. Een vaste maandcadans sluit ook niet aan op de huidige cursuslogica: `nextLesson()` kiest de eerste onvoltooide les en het herhalingssysteem werkt per item. Het plan zegt terecht dat voortgangssleutels op les-id plus Latijnse vorm steunen, maar “sleutels blijven gelijk” betekent niet dat een verplaatsing voor bestaande leerders onzichtbaar is: de lesvolgorde bepaalt de eerstvolgende/afgeschermde les en het niveauoverzicht groepeert op `lv` (als ook die waarde verandert, kan het getoonde niveau veranderen).
>
> **Wat ik anders zou doen en in welke volgorde:**
>
> 1. Markeer de `gpast`-wijziging als al aanwezig op main; controleer de huidige tekst alleen op interne tegenspraak, zonder onbevestigde nieuwe regels toe te voegen.
> 2. Bouw eerst een kleine tegelherhaling met uitsluitend bestaande contrasten en woorden. Gebruik bijvoorbeeld de drie bestaande `kteb`-items hierboven of `9ra` / `kan9ra` / `9rit`; de prompt kan in het Nederlands vragen om de passende vorm en de leerder bouwt die met tegels. Begin niet met honderden nieuw bedachte zinnen.
> 3. Laat “Even herhalen” alleen verschijnen na twee fouten met hetzelfde expliciete label, zoals “ik-vorm versus woordenboekvorm”. De uitleg blijft één korte Nederlandse regel met de bestaande cursusvormen. Antwoorden blijven tegelreeksen; geen meerkeuzevraag, typveld of audio-only controle.
> 4. Gebruik eerst diezelfde werkwijze voor bestaande vormen uit `gneg` en `gpres`, daarna pas toekomst/andere patronen waarvoor de precieze voorbeeldzin al in de cursus staat. Voeg geen nieuwe zinnen toe die lokale taalcontrole nodig hebben.
> 5. Verplaats `kan` en `pastI` niet als onderdeel van dezelfde eerste wijziging. Meet eerst of de gekoppelde herhaling na niveau 7 het gat al sluit. Als verplaatsen daarna nog nodig is, behandel volgorde, `lv`, plaatsingstest, eerstvolgende les en bestaande voortgang samen als een aparte migratiebeslissing; behoud dezelfde item-sleutels, maar beloof geen ongewijzigd leerpad.
>
> **Vermoeden:** korte, herhaalde contrasten zullen de vormen beter laten beklijven dan één latere woordenlijst. Dat is een didactische keuze, geen feit dat uit de huidige bronbestanden volgt; begin daarom met een kleine proef op de genoemde bestaande items.

> **ChatGPT-advies:** **Fase 4 — verrijken**
>
> **Wat klopt — zeker uit main:** er is al materiaal om zonder nieuwe woordlijst meer samenhang te oefenen. `stories2` bevat een aaneengesloten verhaal in vaste bronvolgorde, van `lbare7 w9e3at liya wa7ed l7aja ghriba` en `kont ghadi l lkhdma mlli tkhssrat ttomobil` tot `ghadi nrj3u l3am jay inshallah`. Losse combinaties staan ook al als volledige items: `cafe|3tini wa7ed atay 3afak`, `market|3tini kilu d ttmatim`, `gneg|ma kanshrabsh l9ahwa` en `resto|l7sab 3afak`. Een statische oefening die deze bestaande inhoud beter gebruikt, past bij gratis gebruik en vermijdt afhankelijkheid van een betaalde dienst.
>
> **Wat ontbreekt — zeker:** de gewone lesronde schudt items door elkaar; een verhalenmodus moet de volgorde van `stories2` dus expliciet bewaren en mag er niet op vertrouwen dat de quizvolgorde al een verhaal vormt. De voorgestelde begripskeuze en hele-zinnen-als-tegels wijken af van de vaste antwoordregel. Ook stelt het voorbeeld `3tini lfershita 3afak` een nieuwe combinatie voor met `lfershita`, dat in main onder `north` staat; gebruik dat niet voor algemeen Marokkaans Darija. Het ryal-voorbeeld (“mitin ryal”) vereist lokale prijs-/taalkeuzes die deze opdracht uitdrukkelijk niet kan laten valideren.
>
> **Wat ik anders zou doen en in welke volgorde:**
>
> 1. Maak eerst een stille, tekstuele leesronde voor `stories2`: toon de bestaande zinnen in bronvolgorde met hun tekstbetekenis. Laat daarna twee of drie van precies die oorspronkelijke zinnen reconstrueren via woordtegels. Houd alle tekst zichtbaar; audio is hooguit een extra knop naast de tekst, nooit de oefening zelf.
> 2. Hergebruik vervolgens de bestaande volledige zinnen als combinaties: laat bijvoorbeeld bij de Nederlandse betekenis van `cafe|3tini wa7ed atay 3afak` of `market|3tini kilu d ttmatim` alle woorden in de juiste volgorde aantikken. Zo oefen je een bruikbaar patroon zonder een woordgroep te verzinnen.
> 3. Houd dit statisch in de bestaande cursusbestanden. Geen gegenereerde zinnen of antwoorden via Gemini/een andere externe dienst, geen betaalde API, en geen verplicht luisteren. Laat tegels en feedback op dezelfde vaste bronitems steunen.
> 4. Stel prijsconversies met ryal uit; ze voegen weinig toe aan het leerdoel en de voorgestelde vorm/prijsaanduiding hangt af van lokale kennis. De bestaande aantallen/hoeveelheden, zoals `market2|3tini juj kilu`, kunnen zonder valuta-oefening worden herhaald.
> 5. Behandel Arabisch lezen uitsluitend als een aparte, optionele uitbreiding als dat later een expliciet leerdoel wordt; het is geen voorwaarde om deze fase of de bestaande zinnen te laten werken.
>
> **Vermoeden:** verhaalbegrip kan meer samenhang geven, maar de audit bewijst niet dat extra begripsvragen beter leren dan het zorgvuldig nabouwen van bestaande zinnen. Begin daarom met lezen in volgorde en tegelreconstructie; voeg geen nieuwe vragen toe voordat blijkt dat die zonder nieuwe Darija-items nodig zijn.

**Zo werk ik per fase**

1. Een eigen branch en pull request; niets naar main zonder jouw review.
2. Tests: `npm ci`, `bash tests/check.sh` en `node tools/check.js`, plus een controle met jsdom dat de nieuwe oefening werkt.
3. Bestaande lessen, Latijnse vormen en voortgangssleutels blijven staan. Nieuwe oefeningen krijgen eigen sleutels.
4. Jij zet het op de server met update.sh, zoals altijd.

**Bewust later:** herkennen en zelf maken apart laten tellen in het geheugenmodel. Dat raakt het opslagformaat, dus alleen als apart voorstel met een migratie- en terugvalplan (een nieuw veld naast de bestaande, dat een oude versie gewoon negeert).

## Bewust ongemoeid

Deze audit heeft niets gewijzigd, en ook het plan laat het volgende staan:

- **Audio:** de bestanden, Habibi, Mouna, de DODa-opnames, de afspeelcode en het tempo. Alleen een gewijzigde Arabische tekst krijgt via het bestaande nachtproces nieuwe audio.
- **Accounts en beveiliging:** gebruikers, wachtwoorden (minimaal 6 tekens), sessies, loginlimieten, Funnel en de back-up.
- **Voortgang:** het opslagformaat, `merge`, de versiecontrole en de sleutels les-id plus Latijnse vorm.
- **Bestaande lessen:** id's en Latijnse vormen worden niet hernoemd of verwijderd; een fout item wordt alleen uitgezet.
- **Server:** app/server.py, install.sh en update.sh zijn voor deze voorstellen niet nodig.
- **Jouw eerdere keuzes:** geen typen, geen oefening met alleen audio, geen kindermodus, geen echte foto's, alleen gratis diensten, geen CEFR-labels, geen nieuwe claude.ai-versie, en geen herschrijving naar noordelijke varianten.
- **Deployment:** ik zet niets op de server en merge niets zonder jou.

## Bronnen

- Boers, F. en Lindstromberg, S. (2012). [Experimental and intervention studies on formulaic sequences in a second language](https://doi.org/10.1017/S0267190512000050). Annual Review of Applied Linguistics 32, 83–110. Voor voorstel 7.
- Bardovi-Harlig, K. (2012). [Formulas, routines, and conventional expressions in pragmatics research](https://doi.org/10.1017/S0267190512000086). Annual Review of Applied Linguistics 32, 206–227. Voor voorstel 1.
- Yousefi, M. en Nassaji, H. (2019). [Meta-analyse van 39 studies naar instructie en feedback bij pragmatiek](https://doi.org/10.1075/itl.19012.you). ITL International Journal of Applied Linguistics 170(2). Computerondersteunde instructie had hier grotere effecten dan les in de klas. Voor voorstel 1 en 2.
- Heift, T. (2004). [Corrective feedback and learner uptake in CALL](https://doi.org/10.1017/S0958344004001120). ReCALL 16(2), 416–431. Voor voorstel 5.
- Li, S. (2010). [The effectiveness of corrective feedback in SLA: a meta-analysis](https://doi.org/10.1111/j.1467-9922.2010.00561.x). Language Learning 60(2), 309–365. Voor voorstel 5.
- Yanagisawa, A. (2016). [The effects of receptive and productive word retrieval practice on second language vocabulary learning](https://www.jstage.jst.go.jp/article/katejournal/30/0/30_11/_article). KATE Journal 30, 139–152. Waarom herkennen en zelf maken apart moeten tellen.
- Al in de repository: Rowland (2014) over ophalen uit het geheugen en Kim en Webb (2022) over spreiding, zie docs/CLAUDE-HANDOVER-2026-12.md.
- Uitgangspunt: docs/reviews/didactische-review-2026-12-14.md en docs/prompts/claude-didactische-review-2026-12-14.md.

## Bijlage: validatielijst voor een moedertaalspreker

Deze lijst is voor je vrouw: per item de vraag of zij het zo zegt, en zo niet, hoe dan. De laatste kolom is om in te vullen. Niets uit deze lijst verander ik zonder haar antwoord.

| Latijn | Arabisch | Nederlands nu | Les (niveau) | Vraag | Oordeel |
| --- | --- | --- | --- | --- | --- |
| lmraya | المراية / المرايا | De spiegel | kitchen (5), things (9) | Welke spelling? |  |
| lkessa | الكاشة | De kassa | shop3 (11) | Hoe schrijf je kassa? |  |
| sebb atay | سكب أتاي | Schenk de thee in | drinks (8) | sebb (صب) of skeb (سكب)? |  |
| kul 3otla fiha khir | كل عطلة فيها خير | Elk oponthoud heeft zijn goede kant | proverbs (14) | Zeg je 3otla of t3tila? |  |
| fja2a | فجأة | Plotseling | story (4), freq (15) | Of 3la ghfla? |  |
| shshati2 | الشاطئ | Het strand | hotel (11) | Of lb7er, lplaya? |  |
| fu9ash l2i9la3? | فوقاش الإقلاع؟ | Hoe laat vertrekt hij? | airport (17) | Hoe vraag je dit op het vliegveld? |  |
| ri7la sa3ida / ri7la zwina | رحلة سعيدة / رحلة زوينة | Goede reis | travel2 (11), travel (4) | Of triq ssalama? |  |
| a7lam sa3ida | أحلام سعيدة | Slaap lekker | evening (16) | Zeg je dit tegen kinderen? |  |
| idan | إذن | Dus | conn2 (15) | Of iwa, ya3ni? |  |
| 3adatan | عادة | Meestal | freq (15) | Of f l3ada, 3la l3ada? |  |
| kfa | كفى | Genoeg | quant (12) | Of safi, baraka? |  |
| lberd 9ares | البرد قارس | Bijtend koud | seasons (12) | Zeg je dit? |  |
| l3asifa | العاصفة | De storm | seasons (12) | Welk woord voor storm? |  |
| 9aws 9uzah | قوس قزح | De regenboog | seasons (12) | Hoe noem jij de regenboog? |  |
| t3ban | تعبان | Uitgeput | health3 (10) | Of 3yyan? |  |
| tkellemt m3a zzumala | تكلمت مع الزملا | Ik sprak met collega's | afternoon (16) | Of hdert m3a…? |  |
| 3tader | اعتذر | Sorry zeggen | v4 (7) | Zeg je dit? |  |
| thur inshallah | طهور إن شاء الله | Moge het je reinigen (bij ziekte) | wishes (14) | Wat zeg je tegen een zieke? |  |
| l3a9i9a | العقيقة | Naamfeest baby | life (10) | Of sbu3? |  |
| kantsenna bezzerba | كنتسنى بالزربة | Ik kan niet wachten | future (13) | Klinkt dit natuurlijk? |  |
| l9le9 | القلق | Onrust, angst | health3 (10) | Angst of ergernis? |  |
| 3ndi ddghet | عندي الضغط | Ik heb stress | health3 (10) | Stress of hoge bloeddruk? |  |
| lmard | المرض | Ziekteverlof | office (11) | Ziekte of ziekteverlof? |  |
| llubya | اللوبيا | Sperziebonen | fruit (8) | Witte bonen of sperziebonen? |  |
| lmghrfa | المغرفة | De lepel | kitchen (5) | Gewone lepel of opscheplepel? |  |
| lbu3wid | البوعويد | Peer | fruit (8) | Zeg je dit voor peer? |  |
| lm9abla | المقابلة | De ontvangst, gastvrijheid | manners (14) | Geef een zin waarin je het zegt. |  |
| 7ssen | حسن | Beter | body (2), doctor (5) | Zeg je 7sen of 7ssen? |  |
| lkuskus | الكسكسو | Couscous | cook (4) en drie andere | seksu, kesksu of kuskus? |  |
| salek | سالك | Steil (haar) | looks (10) | Klopt de betekenis? |  |
| 3ndu dd7ka | عندو الضحكة | Hij is altijd vrolijk | character (10) | Zeg je dit? |  |
| shuft lmzyan | شفت المزيان | Ik heb iets moois meegemaakt | emotions2 (10) | Klopt de betekenis? |  |
| khrejt jdid | خرجت جديد | Ik voel me als nieuw | barber (17) | Zeg je dit? |  |
| sewwi ll7ya / 7essen ll7ya | سوي اللحية / حسن اللحية | Trim de baard / Scheer de baard | barber (17) | Klopt het verschil? |  |
| l3guza | العگوزة | Schoonmoeder (ook: oude vrouw) | fam (1) | Beleefd genoeg? |  |
| lwsus | لوسوس | Zwagers (getrouwd met zussen) | family2 (10) | Ken je dit woord? |  |
| zerba | زربة | Snel, haast je | go (2) | Haast, of haast je? |  |
| lkti2ab | الإكتئاب | Depressie | health3 (10) | Begrijpt iedereen dit woord? |  |
| katfekker t2di rasek? | كتفكر تأذي راسك؟ | Denk je eraan jezelf iets aan te doen? | psych (17) | Hoe vraag je dit gewoon? |  |
| katsme3 shi aswat? | كتسمع شي أصوات؟ | Hoor je stemmen? | psych (17) | Natuurlijk zo? |  |
| lplaya | البلايا | Het strand | city (5), hotel (11), north (14) | Zeg je dit? |  |
| lkosina, lfamilya, lbokadiyu | الكوسينا، الفاميليا، البوكادييو | Keuken, familie, broodje | north (14) | Wie zegt dit: ouderen, jongeren? |  |
| lkotchi | الكوتشي | De koets, auto | north (14) | Auto of koets? |  |
| lpeskado, lkotchara | الپيسكادو، الكوتشارا | Vis, lepel | north (14) | Zeg je dit? |  |
| lmutchu | الموتشو | Veel | north (14) | Met l- ervoor? |  |
| ttako | الطاكو | Het blokje, stuk | north (14) | Ken je dit? |  |
| ttabla | الطابلة | De tafel | things (9), north (14) | ttabla of ttebla? |  |
| lfershita, lkamyun | الفرشيطة، الكاميون | Vork, vrachtwagen | kitchen (5), north (14) | Noordelijk of overal? |  |
| ryal | ريال | Rial (20 rial = 1 dirham) | num (1) | Hoe noemen ze in Larache een prijs? |  |
| lk7ba, kank7ab | الكحبة، كنكحب | Hoest, ik hoest | doctor (5), pharmacy (17) | Luister: klinkt de k duidelijk? |  |

Na de shadda-correcties uit fase 0a vraag ik haar ook de veertien woordparen te beluisteren (n99i en n9i, khrej en kherrej, enzovoort).


> **ChatGPT-advies:**
>
> ## Samenvatting ChatGPT
>
> Geprioriteerd advies op basis van de actuele code en lesinhoud op `main`:
>
> 1. **Eerst de antwoordregel overal afdwingen.** Main bevat al vaste dialogen en reacties, maar gebruikt op verschillende plekken antwoordkeuzes; de normale quiz toont ook `opts`. Fase 2 moet dus eerst elk antwoord omzetten naar woordtegels in volgorde. Geen typvelden en geen audio-only vragen; toon altijd tekst.
> 2. **Daarna betrouwbare tegels en feedback.** Gebruik bij bestaande zinnen zoals `gneg|ma kanshrabsh l9ahwa` en `market|3tini kilu d ttmatim` alleen vaste, betekenisvolle distractors met een zeker foutlabel. Laat één herkansing met dezelfde tegels toe en houd de eerste poging apart in de voortgang. Accepteer geen nieuwe woordvolgorde op basis van een vermoeden.
> 3. **Vereenvoudig fase 3.** De `gpast`-uitleg staat al op main. Koppel bestaande vormen zoals `verbs1|kteb`, `kan|kanktb` en `pastI|ktebt` met een korte tegelherhaling. Voeg geen grote reeks nieuwe zinnen toe en verplaats niveau-17-lessen pas na een aparte controle van volgorde en niveauweergave.
> 4. **Laat fase 4 uit bestaand materiaal groeien.** Begin met de vaste volgorde van `stories2` en reconstrueer bestaande cursuszinnen met woordtegels. Hergebruik concrete zinnen als `cafe|3tini wa7ed atay 3afak`; gebruik geen noordelijk gemarkeerde `lfershita`, nieuwe onbevestigde woordgroepen, lokale ryal-conversies of betaalde/generatieve diensten.
> 5. **Los de beeldfouten apart op.** `resto|bla 7arr` en `cafe|sukkar` zijn concrete controlevoorbeelden voor ontkenning en een verkeerde suikerafbeelding; het beeld blijft altijd aanvullend bij tekst.
>
> **Zeker:** de genoemde gedragspunten en lesvoorbeelden zijn rechtstreeks terug te vinden in de huidige `main`-bestanden. **Vermoedens:** vrije tijdwoordvolgorde en het leerwinst-effect van nieuwe verhaalvragen vragen niet om aannemen; laat ze buiten de eerste uitvoering zolang ze niet uit bestaande lesvormen volgen.
