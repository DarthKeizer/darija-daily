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
- Of op de server: maak een nieuwe OpenRouter-sleutel en kies op openrouter.ai/models een gratis model (naam eindigt op `:free`). Zet sleutel en modelnaam in `.env`. Gratis modellen hebben een daglimiet en zijn minder goed in Darija.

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

## Bijwerken

Gaat vanzelf: de server kijkt elke week op GitHub of er nieuwe lessen zijn en maakt dan ook de audio. Handmatig kan ook:

    sudo /opt/darija-src/update.sh

Je sleutels en je voortgang blijven bewaard.

## Handig om te weten

- **Mannenstem:** zet in `.env` `EDGE_VOICE=ar-MA-JamalNeural`, herstart en draai stap 3 opnieuw.
- **Werkt de gratis stem ooit niet meer:** zet `TTS_PROVIDER=openrouter` (OpenAI-stem, kost een paar cent) of `azure`.
- **Meer gebruikers:** iemand anders in huis opent `http://192.168.178.100:8095/?profiel=naam` en krijgt dan een eigen voortgang.
- **Wachtwoord:** zet `APP_PASSWORD=` in `.env` als je de app wilt afschermen.
- **Status en fouten bekijken:** `sudo systemctl status darija` en `sudo journalctl -u darija -n 50`.
- **Spreken (🎤):** dat werkt alleen via https. Thuis over gewoon http zie je de knop niet; typen werkt altijd.
- **Model:** werkt de stem of de gesprekspartner niet, kijk dan op openrouter.ai/models of de modelnamen in `.env` nog bestaan, en bekijk `sudo journalctl -u darija -n 50`.
- **Openstellen:** zet de poort niet open naar internet. Gebruik WireGuard.
