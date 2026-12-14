#!/usr/bin/env python3
"""Maak voor alle cursuszinnen audio met de Darija-stem Habibi-TTS (vooraf, op de server).

Schrijft /var/lib/darija/audio-habibi/<sha1(tekst)>.mp3; de server speelt die af en valt anders terug op Mouna.
Hervatbaar: wat al bestaat wordt overgeslagen. Stopt na MAX_HOURS (standaard 5) zodat het 's nachts blijft.
"""
import hashlib
import json
import os
import pathlib
import pwd
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import habibi_proef as hp  # noqa: E402

DATA = pathlib.Path(os.environ.get("DATA_DIR", "/var/lib/darija"))
OUT = DATA / "audio-habibi"
WEB = pathlib.Path(os.environ.get("WEB_DIR", "/opt/darija/app/web"))
WORK = pathlib.Path(os.environ.get("HABIBI_DIR", "/opt/darija-habibi"))
MAX_HOURS = float(os.environ.get("MAX_HOURS", "5"))
STATUS = DATA / "habibi_status.json"
# Korte woorden en zinnen (minder dan KORT bytes) kreeg Habibi te kort: het eind viel weg ("ana mzowwej" zonder j).
# Daarom krijgen ze een vaste, ruimere lengte. Het merkbestand zorgt dat bestaande korte bestanden één keer
# opnieuw worden gemaakt.
# Heel korte woorden (minder dan MINI bytes, zoals أنا) laat het script aan F5 zelf over: met een vaste
# minimumlengte ging Habibi daar na het woord verder brabbelen ("ana merizerwi").
KORT = int(os.environ.get("KORT_BYTES", "24"))  # ongeveer 1-2 woorden in Arabisch schrift
MINI = 10
KORT_MERK = OUT / ".kort-v2"
MINI_MERK = OUT / ".kort-v3"


def gen_text(t):
    return (t if t[-1] in ".!?؟،" else t + ".") + " "


def owner():
    try:
        p = pwd.getpwnam("darija")
        return p.pw_uid, p.pw_gid
    except KeyError:
        return None


def texts():
    seen, out = set(), []
    for ar, _lat, _nl in hp.course_items(WEB):
        t = ar.replace("…", "").strip()
        if t and t not in seen:
            seen.add(t)
            out.append(t)
    return out


def cleanup_override():
    """Eenmalige "nu alles maken"-override weg zodra alles klaar is; daarna weer alleen 's nachts max 5 uur."""
    nu = pathlib.Path("/etc/systemd/system/darija-habibi.service.d/nu.conf")
    if nu.exists():
        try:
            nu.unlink()
            subprocess.run(["systemctl", "daemon-reload"], check=False)
            print("Alles klaar: tijdgrens terug naar 5 uur per nacht.")
        except OSError as e:
            print("Kon nu.conf niet weghalen:", e)


def main():
    t_start = time.time()
    own = owner()
    OUT.mkdir(parents=True, exist_ok=True)
    if own:
        os.chown(OUT, *own)
    todo_all = texts()
    if not KORT_MERK.exists():
        weg = 0
        for t in todo_all:
            f = OUT / f"{hashlib.sha1(t.encode()).hexdigest()}.mp3"
            if len(t.encode()) + 2 < KORT and f.exists():
                f.unlink()
                weg += 1
        KORT_MERK.write_text(time.strftime("%Y-%m-%d %H:%M"), encoding="utf-8")
        print(f"{weg} korte zinnen worden opnieuw gemaakt (eind werd afgekapt)")
    if not MINI_MERK.exists():
        weg = 0
        for t in todo_all:
            f = OUT / f"{hashlib.sha1(t.encode()).hexdigest()}.mp3"
            # alles wat met de oude regel (vaste minimumlengte, sinds .kort-v2) is gemaakt, opnieuw
            if (len(gen_text(t).encode()) < KORT and f.exists() and KORT_MERK.exists()
                    and f.stat().st_mtime >= KORT_MERK.stat().st_mtime):
                f.unlink()
                weg += 1
        MINI_MERK.write_text(time.strftime("%Y-%m-%d %H:%M"), encoding="utf-8")
        print(f"{weg} korte woorden worden opnieuw gemaakt (brabbelen na het woord)")
    todo = [t for t in todo_all if not (OUT / f"{hashlib.sha1(t.encode()).hexdigest()}.mp3").exists()]
    print(f"{len(todo_all)} zinnen, nog {len(todo)} te maken")
    if not todo:
        cleanup_override()
        return

    import numpy as np
    import soundfile as sf
    import torch
    from huggingface_hub import hf_hub_download
    from f5_tts.infer.utils_infer import infer_process, load_model, load_vocoder, preprocess_ref_audio_text
    from f5_tts.model import DiT

    torch.set_num_threads(int(os.environ.get("THREADS", str(max(2, (os.cpu_count() or 4) - 4)))))
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    ckpt = hf_hub_download(hp.REPO, "model_ema.safetensors")
    vocab = hf_hub_download(hp.REPO, "vocab.txt")
    model = load_model(DiT, dict(dim=1024, depth=22, heads=16, ff_mult=2, text_dim=512, conv_layers=4),
                       ckpt, vocab_file=vocab, device=dev)
    vocoder = load_vocoder("vocos", device=dev)
    WORK.mkdir(parents=True, exist_ok=True)
    ref_wav, ref_text, _src = hp.find_reference(WORK)
    ref_audio, ref_text = preprocess_ref_audio_text(ref_wav, ref_text)
    nfe = int(os.environ.get("NFE", "24"))
    info = sf.info(ref_audio)
    ref_sec = info.frames / info.samplerate
    ref_bytes = len(ref_text.encode()) + (1 if len(ref_text[-1].encode()) == 1 else 0)

    def lengte(gen):
        """Totale lengte (referentie + nieuwe zin) voor korte zinnen; None = F5 schat zelf."""
        b = len(gen.encode())
        if b >= KORT or b < MINI:
            return None
        schatting = ref_sec / ref_bytes * b / hp.SPEED
        return ref_sec + schatting + 0.4

    done = 0
    for t in todo:
        if time.time() - t_start > MAX_HOURS * 3600:
            print("Tijd op voor deze nacht; morgen verder.")
            break
        txt = gen_text(t)
        try:
            wav, sr, _ = infer_process(ref_audio, ref_text, txt, model, vocoder, nfe_step=nfe, cfg_strength=2.0,
                                       sway_sampling_coef=-1.0, speed=hp.SPEED, device=dev,
                                       fix_duration=lengte(txt),
                                       show_info=lambda *a, **k: None)
        except Exception as e:  # noqa: BLE001
            print("  fout bij", t, ":", e)
            continue
        wav = np.concatenate([np.asarray(wav, dtype="float32"), np.zeros(int(sr * 0.35), dtype="float32")])
        dest = OUT / f"{hashlib.sha1(t.encode()).hexdigest()}.mp3"
        with tempfile.TemporaryDirectory() as td:
            w = pathlib.Path(td) / "a.wav"
            sf.write(w, wav, sr)
            tmp = dest.with_suffix(".tmp")
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(w), "-codec:a", "libmp3lame", "-q:a", "4",
                            "-f", "mp3", str(tmp)], check=True)
        if own:
            os.chown(tmp, *own)
        os.chmod(tmp, 0o640)
        tmp.replace(dest)
        done += 1
        if done % 25 == 0:
            print(f"  {done}/{len(todo)}")
    left = len(todo) - done
    STATUS.write_text(json.dumps({"klaar": len(todo_all) - left, "totaal": len(todo_all),
                                  "laatste_run": time.strftime("%Y-%m-%d %H:%M")}), encoding="utf-8")
    print(f"Klaar voor nu: {done} gemaakt, nog {left} over.")
    if left == 0:
        cleanup_override()


if __name__ == "__main__":
    main()
