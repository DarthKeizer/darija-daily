#!/usr/bin/env python3
"""Accounts beheren op de server.

  darija-users list
  darija-users add NAAM [--admin]     (vraagt om een wachtwoord)
  darija-users passwd NAAM            (nieuw wachtwoord, ook als je het vergeten bent)
  darija-users admin NAAM             (beheerder maken)
  darija-users del NAAM
"""
import getpass
import hashlib
import json
import os
import pathlib
import re
import secrets
import sys

DATA = pathlib.Path(os.getenv("DATA_DIR", "/var/lib/darija"))
USERS_F = DATA / "users.json"
SESS_F = DATA / "sessions.json"


class Kapot(Exception):
    pass


def load_users():
    """Ontbrekend bestand = nog geen accounts. Een bestaand maar onleesbaar of ongeldig
    bestand nooit als leeg behandelen: dan zou een nieuw account alle andere overschrijven."""
    if not USERS_F.exists():
        return {}
    try:
        data = json.loads(USERS_F.read_text())
    except (OSError, ValueError) as exc:
        raise Kapot(f"Kan {USERS_F} niet lezen ({exc}).") from exc
    if not isinstance(data, dict):
        raise Kapot(f"{USERS_F} heeft een ongeldig formaat.")
    return data


def load_sessions():
    # Sessies mogen bij een fout wel leeg: dan moet iedereen alleen opnieuw inloggen.
    try:
        data = json.loads(SESS_F.read_text())
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def save(f, obj):
    tmp = f.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False))
    os.chmod(tmp, 0o600)
    tmp.replace(f)


def hash_pw(pw):
    salt = secrets.token_bytes(16)
    return salt.hex() + "$" + hashlib.scrypt(pw.encode(), salt=salt, n=2**14, r=8, p=1).hex()


MIN_PW = 6  # zelfde als de server


def ask_pw():
    while True:
        a = getpass.getpass(f"Wachtwoord (min. {MIN_PW} tekens): ")
        if len(a) < MIN_PW:
            print("Te kort.")
            continue
        if getpass.getpass("Nog een keer: ") != a:
            print("Niet hetzelfde, probeer opnieuw.")
            continue
        return a


def main(argv):
    if len(argv) < 1 or argv[0] not in ("list", "add", "passwd", "admin", "del"):
        print(__doc__)
        return 1
    cmd = argv[0]
    try:
        us = load_users()
    except Kapot as exc:
        print(f"{exc} Er is niets veranderd. Zet eerst een back-up terug "
              "(zie LEESMIJ, Back-up) of herstel het bestand met de hand.", file=sys.stderr)
        return 2
    if cmd == "list":
        for n, u in sorted(us.items()):
            print(n + ("  (beheerder)" if u.get("admin") else ""))
        if not us:
            print("Nog geen accounts.")
        return 0
    if len(argv) < 2:
        print(__doc__)
        return 1
    name = re.sub(r"[^a-z0-9_-]", "", argv[1].lower())[:40]
    if not name:
        print("Ongeldige naam.")
        return 1
    if cmd == "add":
        if name in us:
            print("Bestaat al. Gebruik passwd om het wachtwoord te wijzigen.")
            return 1
        admin = "--admin" in argv or not us  # het eerste account is altijd beheerder
        us[name] = {"pw": hash_pw(ask_pw()), "admin": admin}
        save(USERS_F, us)
        print(f"Account {name} gemaakt" + (" (beheerder)." if admin else "."))
    elif name not in us:
        print("Onbekende gebruiker.")
        return 1
    elif cmd == "passwd":
        us[name]["pw"] = hash_pw(ask_pw())
        save(USERS_F, us)
        save(SESS_F, {k: v for k, v in load_sessions().items() if not (isinstance(v, dict) and v.get("user") == name)})
        print("Wachtwoord gewijzigd; oude inlogsessies zijn uitgelogd.")
    elif cmd == "admin":
        us[name]["admin"] = True
        save(USERS_F, us)
        print(f"{name} is nu beheerder.")
    elif cmd == "del":
        if len(us) <= 1:
            print("Het laatste account kan niet weg: dan is de app voor iedereen open. Er is niets veranderd.")
            return 1
        if us[name].get("admin") and sum(1 for u in us.values() if u.get("admin")) <= 1:
            print("De laatste beheerder kan niet weg. Maak eerst iemand anders beheerder (admin NAAM).")
            return 1
        del us[name]
        save(USERS_F, us)
        save(SESS_F, {k: v for k, v in load_sessions().items() if not (isinstance(v, dict) and v.get("user") == name)})
        print(f"{name} verwijderd en uitgelogd (voortgang blijft bewaard).")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
