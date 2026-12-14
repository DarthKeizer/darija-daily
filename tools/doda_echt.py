#!/usr/bin/env python3
"""Zoek cursuszinnen die in atlasia/DODa-audio-dataset door een echte Marokkaan zijn ingesproken
en zet die opnames klaar in /var/lib/darija/audio-echt (ook uit andere open Darija-spraakdatasets)/<sha1(tekst)>.mp3.
De server speelt een echte opname af als die er is, anders Habibi, anders Mouna.

Afgeschermde dataset: eerst toegang op Hugging Face en eenmalig inloggen (tools/habibi_stem.sh doet dat).
Gebruik: sudo bash /opt/darija-src/tools/doda_echt.sh
Alleen voor eigen, niet-commercieel gebruik (zie de licentie op de datasetpagina).
"""
import hashlib
import io
import json
import os
import pathlib
import pwd
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import habibi_proef as hp  # noqa: E402

DATASETS = ("atlasia/DODa-audio-dataset", "BounharAbdelaziz/Morocco-Darija-Speech-35h-Fixed",
            "BounharAbdelaziz/Dvoice-v2-cleaned")  # Wiki-Audio (7 GB) leverde 0 op: niet meer
DATA = pathlib.Path(os.environ.get("DATA_DIR", "/var/lib/darija"))
OUT = DATA / "audio-echt"
WEB = pathlib.Path(os.environ.get("WEB_DIR", "/opt/darija/app/web"))

HARAKAT = re.compile(r"[ً-ٰٟـ]")
NOT_LETTER = re.compile(r"[^ء-ي\s]")


def norm(t: str) -> str:
    """Zelfde zin, andere schrijfwijze: klinkertekens, hamza-vormen en leestekens negeren."""
    t = HARAKAT.sub("", t)
    t = re.sub("[أإآٱ]", "ا", t).replace("ى", "ي").replace("ة", "ه").replace("ؤ", "و").replace("ئ", "ي")
    t = NOT_LETTER.sub(" ", t)
    return " ".join(t.split())


def owner():
    try:
        p = pwd.getpwnam("darija")
        return p.pw_uid, p.pw_gid
    except KeyError:
        return None


def main():
    import pyarrow.parquet as pq
    import soundfile as sf
    from huggingface_hub import HfApi, hf_hub_download

    want = {}
    for ar, _lat, _nl in hp.course_items(WEB):
        t = ar.replace("…", "").strip()
        n = norm(t)
        if n:
            want.setdefault(n, set()).add(t)
    print(f"{len(want)} verschillende cursuszinnen/woorden")

    OUT.mkdir(parents=True, exist_ok=True)
    own = owner()
    if own:
        os.chown(OUT, *own)

    found, total_rows = {}, 0
    files = []
    for ds in DATASETS:
        try:
            files += [(ds, f) for f in sorted(HfApi().list_repo_files(ds, repo_type="dataset")) if f.endswith(".parquet")]
        except Exception as e:  # noqa: BLE001
            print(f"  {ds} overgeslagen (geen toegang?): {str(e).splitlines()[0][:100]}")
    for i, (ds, pf) in enumerate(files, 1):
        try:
            path = hf_hub_download(ds, pf, repo_type="dataset")
        except Exception as e:  # noqa: BLE001
            print(f"  {ds}/{pf} overgeslagen: {str(e).splitlines()[0][:100]}")
            continue
        cols = pq.read_schema(path).names
        audio_col = next((c for c in cols if "audio" in c.lower()), None)
        text_cols = [c for c in cols if c != audio_col and ("darija" in c.lower() or "arab" in c.lower()
                                                          or "text" in c.lower() or "transcri" in c.lower())]
        if not audio_col or not text_cols:
            continue
        texts = pq.read_table(path, columns=text_cols).to_pylist()
        total_rows += len(texts)
        hits = {}
        for idx, row in enumerate(texts):
            for c in text_cols:
                v = row.get(c)
                if isinstance(v, str):
                    n = norm(v)
                    if n in want and n not in found and n not in hits:
                        hits[n] = idx
        if hits:
            table = pq.read_table(path, columns=[audio_col])
            for n, idx in hits.items():
                a = table.slice(idx, 1).to_pylist()[0][audio_col]
                if not isinstance(a, dict) or not a.get("bytes"):
                    continue
                try:
                    data, sr = sf.read(io.BytesIO(a["bytes"]))
                except Exception:  # noqa: BLE001
                    continue
                with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
                    sf.write(tmp.name, data, sr)
                    for t in want[n]:
                        mp3 = OUT / f"{hashlib.sha1(t.encode()).hexdigest()}.mp3"
                        if mp3.with_suffix(".mp3.fout").exists():
                            continue  # in de app als fout gemeld: niet opnieuw neerzetten
                        r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp.name, "-af",
                                            "highpass=f=70,loudnorm=I=-18:TP=-1.5:LRA=11,apad=pad_dur=0.3",
                                            "-ac", "1", "-c:a", "libmp3lame", "-q:a", "4", str(mp3)])
                        if r.returncode == 0:
                            if own:
                                os.chown(mp3, *own)
                            os.chmod(mp3, 0o640)
                found[n] = idx
        print(f"  {ds} deel {i}/{len(files)}: {len(found)} gevonden tot nu toe")

    status = {"cursus": len(want), "gevonden": len(found), "dataset_rijen": total_rows}
    (DATA / "echt_status.json").write_text(json.dumps(status), encoding="utf-8")
    print(f"== {len(found)} van de {len(want)} cursuszinnen/woorden hebben nu een echte opname "
          f"({total_rows} opnames doorzocht). De rest blijft Habibi.")
    for n in list(found)[:10]:
        print("   ", next(iter(want[n])))


if __name__ == "__main__":
    main()
