# Code review en implementatieplan — Darija Daily

**Datum:** 14 december 2026  
**Repository:** https://github.com/DarthKeizer/darija-daily  
**Beoordeelde basis:** `main` op commit `60bbf8080e19d6928bfa8894cbecb79482dbc804`  
**Status:** review en voorstel; nog geen applicatiecode gewijzigd.

## Doel en randvoorwaarden

Deze review is bedoeld om concrete risico's te verhelpen zonder bestaande functionaliteit te breken.

Harde randvoorwaarden:
- Geen verlies van accounts, wachtwoorden, sessies of leerprogressie.
- Geen wijziging aan bestaande audiobestanden, audio-generatie, stemselectie of audio-afspeelcode.
- Geen directe wijzigingen op de draaiende productie-installatie.
- Werk in kleine, afzonderlijke wijzigingen op een feature branch, met tests en een PR naar `main`.
- Geen grote refactoring of onnodige architectuurwijzigingen.
- Maak vóór migraties of destructieve acties herstelbare back-ups en test herstel.

## Bevindingen en voorgestelde aanpak

### 1. Sessie blijft mogelijk bruikbaar na accountverwijdering
**Bestanden:** `app/server.py` (sessiecontrole rond regels 235–247; verwijderen rond 389–397), `tools/users.py` (verwijderen rond 94–97).  
**Risico:** de webroute voor accountverwijdering verwijdert de gebruiker uit `users.json`, maar verwijdert niet expliciet alle sessies van die gebruiker. De huidige `current_user()` controleert ook of de gebruikersnaam nog bestaat. Bij opnieuw aanmaken van dezelfde gebruikersnaam kan een oude sessie daardoor opnieuw geldig worden. De CLI-verwijderroute ruimt sessies evenmin op.  
**Voorstel:** trek bij verwijderen alle sessies van de gebruiker in, zowel via webroute als CLI. Test ook verwijderen en opnieuw aanmaken van dezelfde gebruikersnaam. Op langere termijn is een onveranderlijk account-ID voor sessies en voortgang robuuster dan gebruikersnamen.

### 2. Laatste account/beheerder beschermen
**Bestanden:** `app/server.py` (delete-user route rond 389–397), `tools/users.py` (del-commando rond 94–97).  
**Risico:** de CLI kan het laatste account verwijderen. De server heeft dan geen accounts meer; de toegangscontrole gedraagt zich anders voor lokaal/LAN-verkeer dan voor Funnel-verkeer. Ook kan het laatste beheeraccount verdwijnen.  
**Voorstel:** voorkom verwijdering van het laatste account en van de laatste beheerder, tenzij er een expliciete, gedocumenteerde herstelprocedure wordt gebruikt. Pas dezelfde regel toe in webinterface en CLI.

### 3. Beschadigd users.json kan worden overschreven
**Bestand:** `tools/users.py`, met name `load()` rond regels 24–28 en account toevoegen rond 74–80.  
**Risico:** `load()` geeft bij iedere lees- of JSON-fout een lege dictionary terug. Bij een bestaand maar beschadigd of onleesbaar bestand kan het toevoegen van een gebruiker daardoor bestaande accountgegevens overschrijven.  
**Voorstel:** onderscheid een ontbrekend bestand van een bestaand ongeldig bestand. Stop bij corruptie met een duidelijke foutmelding en wijzig het bestand niet. Voeg een regressietest toe die bewijst dat corrupte accountdata behouden blijft.

### 4. Loginbeveiliging en wachtwoordbeleid
**Bestanden:** `app/server.py` (loginlimiet rond 155–196 en loginroute rond 273–279; wachtwoord wijzigen rond 325–360), `tools/users.py` (wachtwoordprompt rond 43–47).  
**Risico:** de huidige limiet is gekoppeld aan de combinatie IP-adres en gebruikersnaam. De in-memory dictionary kan groeien doordat verlopen sleutels niet centraal worden opgeschoond. Wachtwoorden mogen momenteel minimaal zes tekens lang zijn.  
**Voorstel:** voeg gecontroleerde limieten per IP en per account toe, ruim verlopen pogingen op en begrens de opslag. Verhoog de minimumlengte naar 12 tekens, maar maak de wijziging compatibel met bestaande accounts: bestaande wachtwoorden mogen niet ongeldig worden gemaakt zonder expliciete wachtwoordwijziging. Test login, wachtwoord wijzigen, resetten en sessie-intrekking.

### 5. Authenticatie-uitzondering voor interne TTS-token expliciet testen
**Bestand:** `app/server.py`, middleware rond regels 266–279.  
**Risico:** een geldige `TTS_CHECK_TOKEN` geeft een uitzondering op sessie-authenticatie voor `/api/tts` en `/api/tts-check`. Dit kan bewust zijn voor interne audiogeneratie, maar moet beperkt en aantoonbaar blijven.  
**Voorstel:** documenteer de uitzondering en test dat alleen de bedoelde routes deze token accepteren. Controleer dat de token niet in browsercode, publieke bestanden of logs terechtkomt. Verander de audiofunctionaliteit zelf niet.

### 6. Lokale voortgang is niet per account gescheiden
**Bestanden:** `app/web/index.html` (lokale sleutel rond regels 292–294 en synchronisatie rond 357–364), `app/web/shim.js` (account-/opslagkoppeling).  
**Risico:** de lokale opslag gebruikt een vaste sleutel (`darija-daily-v1`). Op een gedeeld apparaat kan lokale voortgang van de ene gebruiker met een ander account worden gesynchroniseerd. De dagdoelgegevens gebruiken daarnaast een aparte lokale sleutel en moeten ook worden meegenomen.  
**Voorstel:** scheid lokale opslag per geauthenticeerd account. Ontwerp de eerste koppeling zorgvuldig: lokale voortgang mag niet stilzwijgend worden overschreven of aan het verkeerde account worden gekoppeld. Maak vóór migratie een herstelbare kopie van bestaande lokale data. Behandel dagdoeldata op dezelfde manier. Test bestaande installaties met lokale voortgang, nieuwe accounts, uitloggen/inloggen en meerdere accounts op één apparaat.

### 7. Merge van voortgang is niet altijd een veld-voor-veld-merge
**Bestand:** `app/web/index.html`, merge-/sync-code rond regels 357–364.  
**Risico:** wanneer de `r`-waarden verschillen, kiest de bestaande mergefunctie de volledige versie met de hoogste `r`. Alleen bij gelijke `r` worden onderdelen samengevoegd. Dit kan lokale of servervoortgang laten vallen.  
**Voorstel:** documenteer de betekenis van `r` en ontwerp een expliciete, geteste merge. Behoud alle unieke dagen, woorden, lesresultaten en relevante SRS-gegevens waar dat inhoudelijk veilig kan. Bij conflicten die niet automatisch veilig zijn: meld het conflict en bewaar beide versies in plaats van stilzwijgend gegevens te verwijderen.

### 8. Gelijktijdige opslag vanaf meerdere apparaten
**Bestanden:** `app/server.py` (progress PUT rond regels 418–434), `app/web/shim.js` en `app/web/index.html` (sync/save rond 357–364).  
**Risico:** de server vervangt het volledige voortgangsobject. Twee apparaten of browsertabbladen kunnen elkaars wijzigingen overschrijven. Alleen server-side versiecontrole is niet genoeg: de client moet de versie ophalen en terugsturen.  
**Voorstel:** implementeer versiecontrole end-to-end (bijvoorbeeld ETag/If-Match of een expliciet versienummer) in server én client. Definieer gedrag voor ontbrekende en verouderde versies; laat oude clients niet stilzwijgend onbeperkt overschrijven. Test twee gelijktijdige clients en conflict-/herstelgedrag.

### 9. Betekenis van geoefend versus beheerst
**Bestand:** `app/web/index.html` (SRS-registratie rond regels 350 en 458; teller rond 490).  
**Risico:** een fout antwoord kan een SRS-record aanmaken. De bestaande teller `known()` gebruikt een drempel `b >= 2`, terwijl andere onderdelen aanwezigheid van een SRS-record of een andere drempel gebruiken. Eén goed antwoord betekent niet automatisch dat een woord beheerst wordt.  
**Voorstel:** definieer afzonderlijk: gezien/doorgelopen, geoefend en beheerst. Gebruik die definities consequent in voortgang, ontgrendeling en niveau-inschatting. Verander bestaande voortgang niet zonder migratieplan. Test fout antwoord, eerste goede antwoord, herhaalde goede antwoorden en placement test.

### 10. CEFR-labels zijn afgeleid van afgeronde lessen
**Bestand:** `app/web/index.html`, niveau-inschatting rond regels 490–491 en 501–504.  
**Risico:** A1/A2/B1/B2-labels worden afgeleid van het aantal afgeronde lessen en vormen geen daadwerkelijke CEFR-beoordeling.  
**Voorstel:** gebruik neutrale cursusvoortgangslabels, of maak expliciet dat het slechts een grove interne indicatie is. Presenteer geen CEFR-niveau als vastgesteld taalniveau zonder toetsing.

### 11. Verkeerde melding bij niet-beschikbare chatprovider
**Bestand:** `app/web/index.html`, chatmelding rond regels 496.  
**Risico:** de melding verwijst naar Claude, terwijl de self-hosted server de ingestelde Gemini/OpenRouter-provider gebruikt. Dit is verwarrend voor gebruikers.  
**Voorstel:** toon een neutrale melding die past bij de serverconfiguratie. Wijzig geen audio- of lesfunctionaliteit.

### 12. Back-upfouten worden genegeerd en audio-uitsluiting is onvolledig
**Bestand:** `update.sh`, back-upblok rond regels 23–28.  
**Risico:** het archief sluit alleen `./audio` uit, terwijl er ook `audio-habibi` en `audio-echt` zijn. De constructie `|| true` verbergt back-upfouten. Oude archieven worden verwijderd zonder eerst te controleren of het nieuwe archief leesbaar is.  
**Voorstel:** sluit alle bestaande audiomappen uit wanneer het doel een back-up van account-/voortgangsdata is; controleer het archief met `tar -tzf` of een gelijkwaardige validatie; verwijder oude back-ups pas nadat het nieuwe archief succesvol is aangemaakt en gevalideerd. Laat fouten zichtbaar zijn. Verander of verwijder geen audiobestanden.

### 13. Back-ups staan op dezelfde opslag als de applicatie
**Bestand:** `update.sh` (back-upblok rond regels 23–28); configuratie/documentatie rond `/var/lib/darija/backups`.  
**Risico:** een defect aan de opslag kan zowel de applicatiedata als de back-ups treffen.  
**Voorstel:** dit risico is reëel. Externe, bij voorkeur versleutelde back-up is een afzonderlijke vervolgstap. Als die nu bewust buiten scope blijft, noteer dit als geaccepteerd risico; presenteer lokale back-ups niet als bescherming tegen schijfuitval.

## Implementatievolgorde

1. **Eerst tests en back-upveiligheid:** voeg tests toe voor accountbestanden, sessies, accountverwijdering en voortgang. Controleer een herstelbare back-up van de huidige data.
2. **Accountbeheer:** sessies intrekken, laatste account/beheerder beschermen, corrupt users-bestand veilig afhandelen.
3. **Authenticatie:** rate limiting en wachtwoordbeleid, met compatibiliteit voor bestaande accounts; test TTS-tokenuitzondering.
4. **Voortgang:** eerst datamodel en migratie-/herstelstrategie ontwerpen en testen; daarna lokale opslag per account en veilige merge.
5. **Concurrency:** versiecontrole in server en client samen implementeren.
6. **Voortgangssemantiek en tekst:** onderscheid tussen geoefend/beheerst, CEFR-labels en chatmelding.
7. **Back-ups:** archiefselectie en validatie verbeteren; externe back-up apart plannen.

## Verplichte acceptatietests

- Bestaande gebruikers kunnen blijven inloggen met hun huidige wachtwoord.
- Verwijderen van een gebruiker trekt al diens sessies in; opnieuw aanmaken met dezelfde naam herstelt geen oude sessie.
- Het laatste account en de laatste beheerder kunnen niet per ongeluk worden verwijderd.
- Een beschadigd `users.json` wordt nooit vervangen door een lege of nieuwe gebruikerslijst.
- Lokale voortgang vóór migratie blijft herstelbaar en wordt niet aan een verkeerd account gekoppeld.
- Twee accounts op hetzelfde apparaat zien elkaars lokale voortgang en dagdoel niet.
- Gelijktijdige voortgangswijzigingen veroorzaken geen stille dataverliezen.
- Oude en nieuwe voortgang kunnen worden hersteld bij een mergeconflict.
- Fout beantwoorde woorden worden niet als beheerst geteld.
- Back-up wordt gevalideerd voordat oudere back-ups worden verwijderd.
- Alle bestaande lessen, gebruikersdata en audio blijven intact.

## Expliciet buiten scope

- Geen wijzigingen aan `audio/`, `audio-habibi/`, `audio-echt/` of andere audiobestanden.
- Geen wijzigingen aan TTS-stemmen, audio-generatie, audio-afspeelcode of audio-inhoud.
- Geen hergeneratie, conversie, verplaatsing of verwijdering van audio.
- Geen directe deployment naar de productie-server.
- Geen merge naar `main` zonder expliciete beoordeling en goedkeuring.

## Belangrijke scopebeperking

Dit document beschrijft een code-review van de repository op de genoemde commit. Het bewijst niet dat de live server, firewall, Tailscale-configuratie, actuele back-ups of productiegegevens correct zijn. Die zaken vereisen afzonderlijke controles op de server. Regels zijn indicatief voor de beoordeelde commit en moeten opnieuw worden vastgesteld als `main` verandert.

