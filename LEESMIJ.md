# Darija daily op je eigen server

Deze versie draait helemaal op je Debian-server:

- een natuurlijke vrouwenstem (OpenAI-stem "coral") via je eigen OpenRouter-sleutel, met de opdracht om Marokkaans Darija uit Larache te spreken,
- de gesprekspartner via dezelfde sleutel,
- je voortgang in `/var/lib/darija`,
- elke week automatisch nieuwe lessen uit GitHub.

Je bereikt hem thuis of via WireGuard/Tailscale op `http://192.168.178.100:8095`.

## 1. Sleutel regelen

Je hebt maar één sleutel nodig. Maak op openrouter.ai een **nieuwe** sleutel aan (de oude stond in een chat) en zet er gerust een maandlimiet op, bijvoorbeeld $5. Alle audio voor de hele cursus kost een paar cent; elke zin wordt maar één keer gemaakt en daarna van je server afgespeeld.

Azure (Microsoft) is niet nodig. Wil je later toch de Azure-stem Mouna, zet dan in `.env` `TTS_PROVIDER=azure` en vul de Azure-sleutel in.

## 2. Installeren (vanuit GitHub, dan werkt hij zichzelf bij)

    sudo apt install -y git
    sudo git clone https://github.com/DarthKeizer/darija-daily /opt/darija-src
    sudo /opt/darija-src/install.sh
    sudo nano /opt/darija/.env      # OPENROUTER_API_KEY invullen
    sudo systemctl restart darija

Open daarna `http://192.168.178.100:8095` en zet hem op je telefoon op het startscherm.

## 3. Alle audio alvast maken (eenmalig, een paar minuten)

    sudo -u darija /opt/darija/venv/bin/python /opt/darija/tools/pregenerate.py

Dit maakt een MP3 van alle ongeveer 2840 Arabische zinnen. Woorden die nog ontbreken, bijvoorbeeld bij Mijn woorden of de gesprekspartner, worden vanzelf gemaakt als je erop tikt. Alles wordt bewaard, dus elke zin wordt maar één keer betaald.

## Bijwerken

Gaat vanzelf: de server kijkt elke week op GitHub of er nieuwe lessen zijn en maakt dan ook de audio. Handmatig kan ook:

    sudo /opt/darija-src/update.sh

Je sleutels en je voortgang blijven bewaard.

## Handig om te weten

- **Andere stem:** zet in `.env` bijvoorbeeld `OPENROUTER_TTS_VOICE=nova` of `shimmer`. Herstart daarna en draai stap 3 opnieuw. Wil je dat oude opnames verdwijnen: `sudo rm /var/lib/darija/audio/*.mp3`.
- **Meer gebruikers:** iemand anders in huis opent `http://192.168.178.100:8095/?profiel=naam` en krijgt dan een eigen voortgang.
- **Wachtwoord:** zet `APP_PASSWORD=` in `.env` als je de app wilt afschermen.
- **Status en fouten bekijken:** `sudo systemctl status darija` en `sudo journalctl -u darija -n 50`.
- **Spreken (🎤):** dat werkt alleen via https. Thuis over gewoon http zie je de knop niet; typen werkt altijd.
- **Model:** werkt de stem of de gesprekspartner niet, kijk dan op openrouter.ai/models of de modelnamen in `.env` nog bestaan, en bekijk `sudo journalctl -u darija -n 50`.
- **Openstellen:** zet de poort niet open naar internet. Gebruik WireGuard.
