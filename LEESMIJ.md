# Darija daily op je eigen server

Deze versie draait helemaal op je Debian-server:

- de Marokkaanse computerstem (Azure, stem Mouna of Jamal),
- de gesprekspartner via je eigen OpenRouter-sleutel,
- je voortgang in `/var/lib/darija`.

Je bereikt hem thuis of via WireGuard op `http://192.168.178.111:8095`.

## 1. Sleutels regelen

**Azure (Marokkaanse stem)**

1. Ga naar portal.azure.com en maak een gratis account aan.
2. Kies **Create a resource**, zoek **Speech** en kies **Speech service**.
3. Kies als prijsniveau **Free F0** en als regio **West Europe**.
4. Open de resource en ga naar **Keys and Endpoint**. Kopieer **KEY 1** en de regio (`westeurope`).

**OpenRouter (gesprekspartner)**

Maak op openrouter.ai een **nieuwe** sleutel aan. Gebruik de oude niet meer, want die heb je eerder in een chat geplakt. Zet er eventueel een maandlimiet op.

## 2. Installeren

Zet de zip op de server, bijvoorbeeld vanaf je pc:

    scp darija-server.zip halil@192.168.178.111:~

Op de server:

    unzip darija-server.zip && cd darija-server
    sudo ./install.sh
    sudo nano /opt/darija/.env      # sleutels invullen
    sudo systemctl restart darija

Open daarna `http://192.168.178.111:8095` en zet hem op je telefoon op het startscherm.

## 3. Alle audio alvast maken (eenmalig, een paar minuten)

    sudo -u darija /opt/darija/venv/bin/python /opt/darija/tools/pregenerate.py

Dit maakt een MP3 van alle 2840 Arabische zinnen. Woorden die nog ontbreken, bijvoorbeeld bij Mijn woorden of de gesprekspartner, worden vanzelf gemaakt als je erop tikt. Alles wordt bewaard, dus Azure wordt per zin maar één keer gebruikt. In totaal gaat het om ongeveer 45.000 tekens. Controleer in Azure wat de gratis laag toestaat.

## Bijwerken

Als je een nieuwe zip van mij krijgt:

    unzip -o darija-server.zip && cd darija-server && sudo ./install.sh

Je sleutels en je voortgang blijven bewaard.

## Handig om te weten

- **Andere stem:** zet in `.env` `AZURE_VOICE=ar-MA-JamalNeural` voor een mannenstem. Herstart daarna en draai stap 3 opnieuw.
- **Meer gebruikers:** iemand anders in huis opent `http://192.168.178.111:8095/?profiel=naam` en krijgt dan een eigen voortgang.
- **Wachtwoord:** zet `APP_PASSWORD=` in `.env` als je de app wilt afschermen.
- **Status en fouten bekijken:** `sudo systemctl status darija` en `sudo journalctl -u darija -n 50`.
- **Spreken (🎤):** dat werkt alleen via https. Thuis over gewoon http zie je de knop niet; typen werkt altijd.
- **Model:** werkt de gesprekspartner niet, kijk dan op openrouter.ai/models of de modelnaam in `.env` nog bestaat.
- **Openstellen:** zet de poort niet open naar internet. Gebruik WireGuard.
