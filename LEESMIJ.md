# Darija daily op je eigen server

Deze versie draait helemaal op je Debian-server en is **gratis**:

- de Marokkaanse vrouwenstem **Mouna** via de gratis voorleesdienst van Microsoft Edge, zonder account, sleutel of creditcard,
- je voortgang in `/var/lib/darija`,
- elke week automatisch nieuwe lessen uit GitHub.

Je bereikt hem thuis of via WireGuard/Tailscale op `http://192.168.178.100:8095`.

## 1. Sleutels

Voor de stem heb je **niets** nodig. Let op: dit is de voorleesdienst die Edge zelf gebruikt; Microsoft biedt hem niet officieel aan voor andere apps, dus hij kan ooit stoppen. Wat al gemaakt is, blijft op je server staan en blijft werken.

De **gesprekspartner** (Praten) is optioneel:
- Gratis: gebruik de Praten-tab in de claude.ai-versie.
- Op de server met Google Gemini (gratis, ruime limiet): maak een sleutel op aistudio.google.com (Get API key) en zet die in `.env` achter `GEMINI_API_KEY=`.
- Daarnaast of in plaats daarvan OpenRouter: Gemini wordt eerst geprobeerd, en als het dagquotum op is gaat het gesprek vanzelf verder via OpenRouter. Maak een nieuwe OpenRouter-sleutel en kies op openrouter.ai/models een gratis model (naam eindigt op `:free`). Zet sleutel en modelnaam in `.env`. Gratis modellen hebben een daglimiet en zijn minder goed in Darija.

## 2. Installeren (vanuit GitHub, dan werkt hij zichzelf bij)

    sudo apt install -y git
    sudo git clone https://github.com/DarthKeizer/darija-daily /opt/darija-src
    sudo /opt/darija-src/install.sh
    sudo nano /opt/darija/.env      # alleen nodig voor de gesprekspartner
    sudo systemctl restart darija

Open daarna `http://192.168.178.100:8095` en zet hem op je telefoon op het startscherm.

## 3. Alle audio alvast maken (eenmalig, een paar minuten)

    sudo -u darija /opt/darija/venv/bin/python /opt/darija/tools/pregenerate.py

Dit maakt een MP3 van alle ongeveer 2840 Arabische zinnen (duurt een minuut of tien). Woorden die nog ontbreken, bijvoorbeeld bij Mijn woorden, worden vanzelf gemaakt als je erop tikt. Alles wordt bewaard op je server.

## 4. Accounts en voortgang

Maak je eigen account (je wordt automatisch beheerder):

    darija-users add halil

Vanaf dat moment moet iedereen inloggen op de app. Je oude voortgang onder de naam "halil" blijft gewoon staan.

- **Voortgang bekijken:** in de app staat bovenaan een link **Voortgang**. Als beheerder zie je daar de voortgang van iedereen: dagen op rij, XP, gekende woorden, lessen af en per niveau een balk.
- **Account voor iemand anders:** op de Voortgang-pagina onder **Accounts beheren**, of op de server: `darija-users add jihane`.
- **Wachtwoord vergeten:** op de Voortgang-pagina **Nieuw wachtwoord**, of op de server: `darija-users passwd naam`. Dat werkt ook als je je eigen beheerderswachtwoord kwijt bent.
- **Zelf je wachtwoord wijzigen:** onderaan de Voortgang-pagina.
- **Overzicht:** `darija-users list`

## Wensen en fouten doorgeven

Zet ze als **Issue** op https://github.com/DarthKeizer/darija-daily/issues (bijvoorbeeld "mijn schoonmoeder zegt X in plaats van Y" of "ik wil een oefening met …"). Bij de maandelijkse update worden open issues meegenomen.

## Bijwerken

Gaat vanzelf: de server kijkt elke week op GitHub of er nieuwe lessen zijn en maakt dan ook de audio. Updates gebruiken een fast-forward; lokale wijzigingen worden niet hard overschreven. Handmatig kan ook:

    sudo /opt/darija-src/update.sh

Je sleutels en je voortgang blijven bewaard.

## Handig om te weten

- **Mannenstem:** zet in `.env` `EDGE_VOICE=ar-MA-JamalNeural`, herstart en draai stap 3 opnieuw.
- **Werkt de gratis stem ooit niet meer:** bestaande MP3-bestanden blijven werken. Voor nieuwe audio moet Edge TTS weer beschikbaar zijn; betaalde Azure- en OpenRouter-TTS zijn in deze versie bewust uitgeschakeld.
- **Meer gebruikers:** iemand anders in huis opent `http://192.168.178.100:8095/?profiel=naam` en krijgt dan een eigen voortgang.
- **Wachtwoord:** zet `APP_PASSWORD=` in `.env` als je de app wilt afschermen.
- **Status en fouten bekijken:** `sudo systemctl status darija` en `sudo journalctl -u darija -n 50`.
- **Spreken (🎤):** dat werkt alleen via https. Thuis over gewoon http zie je de knop niet; typen werkt altijd.
- **Model:** werkt de stem of de gesprekspartner niet, kijk dan op openrouter.ai/models of de modelnamen in `.env` nog bestaan, en bekijk `sudo journalctl -u darija -n 50`.
- **Openstellen:** zet de poort niet open naar internet. Gebruik WireGuard of Tailscale. Gebruik HTTPS buiten je vertrouwde thuisnetwerk; de sessiecookie krijgt dan de `Secure`-vlag.
- **Back-up:** elke week maakt de server (`tools/backup.sh`, vanuit `update.sh`) een back-up van accounts, sessies en voortgang in `/var/lib/darija/backups` (de laatste 8 blijven bewaard). Audio gaat niet mee: die is opnieuw te maken. Het archief wordt eerst gecontroleerd; pas daarna worden oude back-ups opgeruimd. Mislukt de back-up, dan staat dat in de uitvoer en eindigt de update met een fout. Let op: de back-up staat op dezelfde schijf als de app en beschermt dus niet tegen schijfuitval. Dat is een bewuste keuze (december 2026: geen externe back-up voor Darija). Terugzetten: `sudo systemctl stop darija && sudo tar -xzf /var/lib/darija/backups/darija-DATUM.tar.gz -C /var/lib/darija && sudo systemctl start darija`.
