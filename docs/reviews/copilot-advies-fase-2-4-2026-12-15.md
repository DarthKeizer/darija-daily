# Copilot-advies bij fase 2-4

## Reikwijdte en uitgangspunten

Dit advies beoordeelt fasen 2, 3 en 4 uit `claude-didactische-audit-2026-12-14.md` aan de hand van de actuele `main` (2dc5b5a), niet alleen de oudere code waarop de audit haar bevindingen baseerde. De huidige cursusinventaris is 133 lessen en 3.007 items. De vaste gesprekken uit fase 1 staan inmiddels op `main` in `app/web/gesprek.js` en worden uitgevoerd door `reageer()` en `dialoog()` in `app/web/index.html`. Die voorstellen moeten dus niet nogmaals als toekomstig werk worden ingepland.

Ik maak onderscheid tussen:

- **Zeker (code/cursus):** rechtstreeks te zien in de huidige bestanden of te reproduceren met de huidige logica.
- **Vermoeden / niet vast te stellen:** taalkundige of didactische claims die ik zonder betrouwbare externe bevestiging niet als feit presenteer. Omdat er geen moedertaalspreker beschikbaar is, adviseer ik zulke onzekerheden niet op te lossen door nieuwe woordvormen te verzinnen of om een validatieronde te vragen.

Alle aanbevelingen hieronder houden de spelregel aan dat een antwoord uitsluitend uit teksttegels bestaat. Een afbeelding mag tekst ondersteunen, maar nooit het antwoord vervangen; audio blijft hoogstens een extraatje. De app moet bruikbaar blijven zonder betaalde dienst, API-sleutel of netwerkafhankelijkheid.

## Fase 2 — Betere tegels en feedback

### Wat klopt

- **Zeker:** de quiz maakt nog steeds willekeurige tegels. In `makeQ()` (`app/web/index.html`) worden de extra tegels uit woorden van andere antwoordopties gehaald. Er is geen relatie tussen zo’n tegel en het specifieke leerdoel.
- **Zeker:** `runQuiz()` (`app/web/index.html`) controleert een tegelantwoord als één volledige, genormaliseerde tekenreeks tegen `it.lat`. Het kan daardoor niet uitleggen of de leerder bijvoorbeeld de verkeerde persoon, tijd of ontkenning koos. De huidige foutfeedback toont de juiste vorm en vertaling, maar markeert de oorzaak niet.
- **Zeker:** na een fout voegt `runQuiz()` een herhaling toe met de typen `say` of `read`, niet met dezelfde tegels. Dat is een bruikbare terugkeer naar de stof, maar niet de tweede tegelpoging die het auditvoorstel beschrijft.
- **Zeker:** de bescherming tegen homografen is beperkt. `ctxFor()` zoekt een eerder geleerde zin waarin de letters van het item letterlijk voorkomen; het model bevat geen betekenis-ID om bijvoorbeeld `kul` als “eet” te onderscheiden van `kul` als “elke”. `makeQ()` filtert opties op onder meer de Nederlandse tekst, niet op een expliciete betekenisrelatie.
- De voorbeelden uit `gneg` (niveau 1; `kanfhem` / `ma kanfhemsh`), `gpast` (niveau 2; `shrebt`, `shrebti`, `shrbat`, `mshina`, `mshaw`) en `market` (niveau 2; `3tini kilu d ttmatim`) geven bestaande, concrete contrasten om mee te beginnen. Dit is veiliger dan nieuwe vervoegingen of synoniemen in de tegels te introduceren.

### Wat ontbreekt

1. **Betekenis en bron per tegel.** Maak onderscheid tussen een vorm die letterlijk in de cursus staat, de les waar die vandaan komt en de betekenis ervan. Een bestaande Latijnse schrijfwijze kan in twee lessen iets anders betekenen.
2. **Geen garantie dat een “foute” tegel ook echt fout is.** Een afleider mag niet toevallig een andere geldige zin vormen. Het auditvoorbeeld met willekeurige volgordes van tijdwoorden vergt bijvoorbeeld expliciete, vooraf vastgelegde antwoordvarianten; de huidige code kan niet zelf vaststellen welke verplaatsing natuurlijk is.
3. **Verschillende foutsoorten vragen verschillende feedback.** Een ontbrekend woord is iets anders dan een extra tegel of een verwisselde volgorde. Zonder gerichte metadata moet de app geen specifieke grammaticale diagnose tonen.
4. **De plaatjeslogica hoort bij deze fase.** `PICS.find()` in `app/web/pics.js` zoekt een trefwoord in de vertaling, inclusief tekst tussen haakjes, zonder ontkenning of “zonder” te interpreteren. Daardoor kan bijvoorbeeld `bla sukkar` (“zonder suiker”) nog steeds een plaatje op basis van “suiker” krijgen. `makeQ()` kan zulke items in een plaatjesvraag opnemen. Dat maakt het plaatje niet alleen decoratief: de koppeling kan het antwoord sturen.
5. **Het oefentype moet tekst blijven.** De huidige plaatjesvraag toont ook de Darija-prompt en tekst bij de opties; behoud dat. Maak geen plaatjes-only of audio-only vraag.

### Wat ik anders zou doen en in welke volgorde

1. **Leg eerst een kleine set veilige regressievoorbeelden vast.** Gebruik alleen bestaande items en hun bestaande vertalingen, onder meer `gneg|ma kanfhemsh`, de vervoegingsrij in `gpast` en `market|3tini kilu d ttmatim`. Leg per voorbeeld vast welke antwoordvorm exact wordt geaccepteerd. Voeg geen nieuwe vormen toe en neem de afleiders uit de bestaande cursus, niet uit een gegenereerde lijst.
2. **Maak daarna afleiders doelgericht en betekenisgebonden.** Pas `makeQ()` in `app/web/index.html` aan zodat een afleider aan een expliciet contrast gekoppeld is, zoals de bestaande `gpast`-vormen `shrebt` tegenover `shrebti` of `shrbat`. Laat een item zonder veilige afleiders gewoon zonder die oefenvorm doorgaan; vul niet op met willekeurige of vermoedelijk “synonieme” vormen.
3. **Voeg vervolgens stapsgewijze feedback toe.** Pas de tegelinteractie in `runQuiz()` aan: toon of het antwoord mist, extra tegels bevat of een andere volgorde heeft; geef één korte uitleg alleen als die rechtstreeks volgt uit de bestaande lesuitleg. Laat daarna één nieuwe poging met dezelfde tegels toe. Als de oorzaak niet eenduidig is, toon alleen het juiste antwoord en de lesuitleg, geen gegokte diagnose.
4. **Behandel alternatieve woordvolgorde pas na expliciete registratie.** De vergelijking mag meerdere antwoorden accepteren als die antwoordvarianten al als goedgekeurd lesmateriaal zijn vastgelegd. Permuteer tijdwoorden niet automatisch. Verifieer in elk geval dat de varianten voor `invite` niet met de foute tegels een tweede geldig antwoord kunnen vormen.
5. **Beperk plaatjes tot ondubbelzinnige betekenissen.** Pas `PICS.find()` en de selectie van `pic` in `makeQ()` zo aan dat ontkenningen, “zonder”-betekenissen en dubbelzinnige omschrijvingen geen misleidend plaatje krijgen. Kies bij twijfel voor een gewone tekstvraag; verander geen Darija-woord op basis van een vermoedelijke taalcorrectie.

### Technische plek

- `app/web/index.html`: `makeQ()` voor opties/tegels; `runQuiz()` voor controle, feedback en herhaling; `practice()` en `review()` voor de selectie van oefenvormen; `ctxFor()` voor zinnen bij losse woorden.
- `app/web/pics.js`: `norm()`, `find()` en de Nederlandse trefwoorden in `P`.
- Tests: breid de bestaande quiz-/gesprekstests onder `tests/app/` uit met vaste gevallen voor een ambigu item, een veilige contrastset, een onjuiste volgorde en een plaatje bij een negatie. Test ook dat een fout geen typen of audio-only antwoord veroorzaakt.

## Fase 3 — Grammatica en werkwoorden terug laten komen

### Wat klopt

- **Zeker:** grammaticale items en voorbeelden komen in de huidige cursus op verschillende momenten terug, maar er is geen foutcategorie in de voortgang die “dezelfde soort grammaticale fout” vastlegt. `runQuiz()` registreert hoofdzakelijk goed/fout voor een item; `practice()` en `review()` plannen de herhaling op basis van die itemvoortgang.
- **Zeker:** `kan` en `pastI` bestaan al als les-ID’s in `app/web/course6.js`, beide op niveau 17. `gpast` staat op niveau 2 in `app/web/course.js`; de latere vormen zijn dus niet geheel afwezig uit de cursus.
- **Zeker:** de specifieke auditbevinding dat `gpast` alleen een misleidende uitgangsregel uitlegt, is verouderd voor de huidige `main`. De huidige uitleg noemt zowel gewone werkwoorden (`shrebt`, `shrebna`, `shrbu`), werkwoorden op een klinker (`klit`, `mshina`, `mshaw`) als enkele veranderende middenklinkers (`shaf` → `shuft`, `ja` → `jit`). Dit bevestigt dat de tekst is uitgebreid; het is geen onafhankelijke taalvalidatie van alle vormen.
- Het idee om grammatica in zinnen te oefenen is sterk. De cursus heeft bruikbare contrasten zonder nieuwe inhoud te maken: `gneg` (niveau 1), `gpast` (niveau 2) en de reeds bestaande items in `kan` en `pastI` (niveau 17).

### Wat ontbreekt

1. **Een vaste fout moet aan een aantoonbaar contrast hangen.** “Twee keer dezelfde soort fout” is nu niet meetbaar: de app bewaart niet of de leerder een tijd-, persoon- of ontkenningsfout maakte. Een trigger op alleen herhaald fout antwoorden zou de belofte van gerichte grammatica-feedback niet waarmaken.
2. **Verplaatsen is niet kosteloos voor de leerder.** De les-ID’s helpen bestaande voortgang te behouden, maar het verplaatsen van `kan` en `pastI` verandert de cursusvolgorde en de zichtbare volgende-lesroute. Het auditplan onderschat die UX-impact wanneer het zegt dat verplaatsing geen voortgangsverlies oplevert.
3. **Een nieuwe grammaticales per niveau vraagt nieuwe gecontroleerde inhoud.** De voorgestelde onderwerpen (onder meer meervoud, aanwijzende woorden, deelwoorden, `rah`/`rani` en `lli`) kunnen niet verantwoord worden toegevoegd op basis van een onbevestigde intuïtie. Ik stel niet voor om daarvoor de niet-beschikbare moedertaalspreker alsnog als afhankelijkheid in te bouwen.
4. **Niet elk goed antwoord is productie.** In de huidige quiz zijn `say` en `read` meerkeuzeherkenning; de echte tegelproductie is `build`. Een herhaalkaart moet dus niet hetzelfde beheersingssignaal geven voor herkennen en zelf samenstellen.

### Wat ik anders zou doen en in welke volgorde

1. **Laat de bestaande lesvolgorde voorlopig staan.** Behoud de sleutels en plaats van `gpast`, `kan` en `pastI`; maak van de verplaatsing geen voorwaarde voor betere herhaling.
2. **Gebruik eerst alleen al bestaande contrasten.** Voeg in `practice()` en `review()` een kleine, begrensde kans toe om de lesvormen die de leerder al heeft gezien opnieuw met tegels te oefenen. Voorbeelden: `shrebt` / `shrebti` / `shrbat` uit `gpast`, en `mshina` / `mshaw` uit dezelfde les. Gebruik voor ontkenning `kanfhem` / `ma kanfhemsh` uit `gneg`. Introduceer geen maandelijkse nieuwe paradigma’s.
3. **Voeg een diagnosekaart pas toe als het antwoord zelf bewijs levert.** Als de bestaande oefening niet kan bepalen welk onderscheid fout ging, bied dan een neutrale herhaling van de relevante les aan in plaats van te zeggen “je vergat de verleden tijd” of “dit is de verkeerde persoon”.
4. **Houd de bestaande SRS-betekenis intact.** Laat een extra grammaticaoefening de lesitems niet onbedoeld als beheerst tellen en verander geen voortgangssleutels. De bestaande tests rond voortgangsberekening moeten dit blijven bewaken.
5. **Pas later, op basis van bestaande broninhoud, de dekking uit.** Een onderwerp komt pas in aanmerking als de cursus het al uitlegt en meerdere eigen voorbeelden heeft. Dat is geen claim dat de voorbeelden dialectologisch volledig of voor iedere regio universeel zijn.

### Technische plek

- `app/web/index.html`: `practice()` en `review()` voor herhaalde blootstelling; `runQuiz()` alleen als er betrouwbare foutmetadata en een passende feedbackroute zijn. Houd rekening met `firstSeen()`, `grade()` en de huidige lesvoortgang.
- `app/web/course.js` en `app/web/course6.js`: bestaande lesdata `gneg`, `gpast`, `kan` en `pastI`; geen nieuwe vormen toevoegen als onderdeel van deze fase.
- `tests/app/`: voeg regressietests toe die bestaande voortgangssleutels behouden, herkennen niet als tegelproductie tellen en een extra grammaticaoefening niet onbedoeld een item als beheerst markeren.

## Fase 4 — Vaste combinaties, verhalen en ryal

### Wat klopt

- **Zeker:** de cursus heeft al bruikbare vaste zinnen. In `market` staat `3tini kilu d ttmatim`; in `market2` staan onder meer `3tini juj kilu` en `3tini lkis`. De bestaande dialoog “Op de markt” in `app/web/gesprek.js` gebruikt de eerste daarvan al. Het auditidee “leer woorden in een bruikbare combinatie” is dus deels al uitgevoerd en hoeft niet als nieuwe taallijst te beginnen.
- **Zeker:** er is bestaand verhalend materiaal: `long` (niveau 3), `story` (niveau 4) en `stories2` (niveau 16). `stories2` bevat opeenvolgende zinnen van de autopech tot de terugreis. Dat maakt een verhaalactiviteit een haalbare presentatievorm voor al geschreven materiaal.
- Het voorbeeld uit het auditplan (“wat ging er kapot?” na de zin over de auto) is een begrijpelijke tekstbegripsvraag, mits de vraag én alle opties tekst blijven.

### Wat ontbreekt

1. **Nieuwe combinaties zijn nieuwe taalinvoer.** Het auditvoorbeeld `3tini lfershita 3afak` is niet hetzelfde als hergebruik van de bestaande woorden: het wordt een nieuwe samengestelde uiting. Zonder onafhankelijke bevestiging zou de app niet moeten aannemen dat iedere combinatie natuurlijk is.
2. **Verhalen en grammaticale nieuwe items moeten niet door elkaar lopen.** `stories2` is een verhaal op niveau 16; de zinnen zijn geen bewijs dat een beginner de vormen al heeft gehad. Een verhaalmodus mag dus geen onbehandelde woorden als fout afrekenen.
3. **Een hele zin als tegel kan de taak onbedoeld in herkenning veranderen.** De audit stelt hele zinnen als laatste tegels voor. Dat kan een volgorde-oefening zijn, maar niet dezelfde productie als losse woorden in de juiste volgorde.
4. **Ryal is expliciet afhankelijk gemaakt van lokale validatie.** Het auditplan zegt zelf dat eerst moet worden vastgesteld hoe prijzen in Larache worden genoemd. Die validatiebron is volgens de gebruiker niet beschikbaar; daarom is dit geen uitvoerbare aanbeveling. De rekenregel “20 ryal = 1 dirham” in `num` bewijst op zichzelf niet dat dit een actuele, algemeen bruikbare winkelcontext is.
5. **De algemene dialectgrens moet zichtbaar blijven.** De huidige bron bevat bijvoorbeeld `north` (niveau 14, noordelijke woorden) en Larache-specifieke context. Gebruik zulke onderdelen niet als basis om noordelijke varianten als algemeen Marokkaans Darija te presenteren. Ik doe hier geen uitspraak over de juistheid van afzonderlijke woorden.
6. **Geen verplichte audio of externe dienst.** De bestaande luisterknop kan optioneel blijven, maar een verhaal moet leesbaar en oplosbaar zijn zonder geluid. Een model/API mag geen verplichte bron van zinnen, vertalingen of feedback worden; dat zou zowel de controleerbaarheid als de gratis/offline bruikbaarheid aantasten.

### Wat ik anders zou doen en in welke volgorde

1. **Begin met hergebruik, niet met nieuwe woordcombinaties.** Maak van bestaande zinnen een korte tegelactiviteit. Bijvoorbeeld: bouw `3tini kilu d ttmatim` in de les `market`; gebruik `3tini juj kilu` uit `market2` alleen als afleider als de vraag het onderscheid tussen één en twee expliciet maakt. Genereer geen `3tini lfershita 3afak` of andere niet-bestaande combinaties.
2. **Maak daarna een kleine tekstuele verhaalproef met bestaande data.** Gebruik `story` of `long` als het materiaal een samenhangende volgorde biedt; daarna kan `stories2` worden gebruikt als gevorderd voorbeeld. Stel één begripsvraag tegelijk met tekstopties, en laat hooguit een afbeelding naast de tekst staan. Houd audio facultatief.
3. **Oefen zinnen als losse woordtegels.** Als de opdracht volgorde oefent, gebruik dan woordtegels zoals in `dialoog()` in `app/web/index.html`, niet één hele-zin-tegel als antwoord. Houd volgordevragen gescheiden van begripvragen.
4. **Koppel verhaalresultaten niet automatisch aan woordbeheersing.** Een goed antwoord op “wat ging er kapot?” bewijst niet dat alle woorden in de zin beheerst zijn. Laat bestaande SRS-items alleen meetellen als de activiteit daadwerkelijk dat item toetst.
5. **Schrap ryal uit de uitvoerbare fase 4 en stel Arabisch lezen uit.** Ryal vereist precies de lokale bevestiging die niet beschikbaar is. Arabisch lezen is een aparte leerdoelkeuze, geen noodzakelijke stap om fase 4 te laten werken; begin daar pas aan als dat doel expliciet gekozen is en houd ook die antwoorden tekstueel.

### Technische plek

- `app/web/gesprek.js`: bestaande regels en dialogen hergebruiken; geen nieuwe Darija-zinnen genereren.
- `app/web/index.html`: `dialoog()` voor tekstuele woordtegels; een eventuele verhaalroute moet expliciet tekstbegrip van tegelproductie onderscheiden en mag het SRS-resultaat niet verkeerd ophogen.
- `app/web/course.js`, `app/web/course3.js` en `app/web/course5.js`: bestaande bronnen `market`, `market2`, `long`, `story` en `stories2`; let erop dat `stories2` niveau 16 is en Larache noemt.
- `tests/app/test_gesprek.js` en de bestaande quiztests: controleer tekstweergave zonder audio, tegelantwoorden en dat begripsvragen geen onbevraagde woorden als beheerst registreren.

## Samenvatting Copilot

1. **Hoogste prioriteit — fase 2:** vervang willekeurige afleiders door kleine, betekenisgebonden contrastsets uit bestaande lessen. Werk daarna feedback en één tweede tegelpoging uit. Accepteer geen alternatieve woordvolgorde zonder expliciet vastgelegde antwoordvariant.
2. **Hoog — fase 2:** voorkom misleidende plaatjes bij ontkenning, “zonder” en dubbelzinnige vertalingen; kies anders voor een tekstvraag met tekstopties.
3. **Hoog — fase 3:** laat `gpast` staan zoals het nu op `main` is en herhaal bestaande grammatica via `gneg`, `gpast`, `kan` en `pastI`. Verplaats geen lessen en voeg geen nieuwe maandelijkse grammatica-inhoud toe zonder betrouwbare bestaande bron.
4. **Daarna — fase 4:** bouw een beperkte verhaal-/tegelproef uit reeds bestaande, samenhangende lessen. Antwoorden blijven teksttegels; geluid en afbeeldingen zijn optioneel en ondersteunend.
5. **Niet opnemen in het plan:** nieuwe woorden of synoniemen die op onbevestigde dialectintuïtie steunen, noordelijke varianten als algemeen Darija, ryal-activiteiten die lokale bevestiging vereisen, verplichte AI/API-kosten, typen en audio-only oefeningen.
6. **Niet opnieuw plannen:** fase 1 met vaste reactieparen en dialogen is al op `main`; verbeter waar nodig de bestaande implementatie in plaats van die voorstellen nogmaals als nieuw werk te tellen.
