#!/usr/bin/env python3
"""Proef: 20 cursuszinnen laten uitspreken door de Darija-stem Habibi-TTS (F5-TTS, Apache-2.0)
en een luisterpagina maken waarop je Habibi en Mouna naast elkaar hoort.

Gebruik (via tools/habibi_proef.sh):  python habibi_proef.py /opt/darija/web/proef
Eigen voorbeeldstem (bijvoorbeeld je vrouw): zet REF_WAV=/pad/naar/opname.wav en
REF_TEXT="precies wat er in de opname gezegd wordt, in Arabisch schrift".
"""
import html
import io
import json
import os
import pathlib
import re
import sys
import time
import urllib.parse

REPO = "Jip7e/habibi-tts-doda-darija"
SPEED = float(os.environ.get("SPEED", "0.7"))  # lager = langzamer; model-standaard 0.95
DATASET = "atlasia/DODa-audio-dataset"
# transcripten van de 'golden prompts' uit de modelpagina (sprekers F1..M3)
GOLDEN = {
    "F1": "هوما مخبيين شي حاجة انا متيقن",
    "F2": "غادي خاصنا نحافضو على الطاقة ديالنا على قبل الطلعة والنزلة",
    "F3": "نستافدو من المدينة وداكشي لي تقدر تعطي",
    "F4": "واش كاتشرب أتاي بلا السكر",
    "M1": "يمكن ما كيعجبكش الطيران من هادشي كلو",
    "M2": "واخا والمشروبات اش نديرو فيهم",
    "M3": "يبان ليا غايجينا جواب اسرع من الناس لي فالاستقبال",
}
ARABIC = re.compile(r"[؀-ۿ]")
ITEM = re.compile(r'\[\s*"((?:[^"\\]|\\.)*)"\s*,\s*"((?:[^"\\]|\\.)*)"\s*,\s*"((?:[^"\\]|\\.)*)"\s*\]')


def course_items(web: pathlib.Path):
    out = []
    for f in sorted(web.glob("course*.js")):
        for ar, lat, nl in ITEM.findall(f.read_text(encoding="utf-8")):
            if ARABIC.search(ar) and "…" not in ar:
                out.append((ar, lat, nl))
    return out


def pick_sentences(items, n):
    """Mix van korte woorden en langere zinnen, verspreid over de hele cursus."""
    short = [x for x in items if len(x[0].split()) <= 2]
    long_ = [x for x in items if len(x[0].split()) >= 4]
    res, seen = [], set()
    for group, k in ((short, n // 3), (long_, n - n // 3)):
        if not group:
            continue
        step = max(1, len(group) // max(1, k))
        for x in group[::step][:k]:
            if x[0] not in seen:
                seen.add(x[0])
                res.append(x)
    return res[:n]


def find_reference(work: pathlib.Path):
    """Zoek een schone voorbeeldopname (3-6 s) met exact transcript."""
    if os.environ.get("REF_WAV") and os.environ.get("REF_TEXT"):
        return os.environ["REF_WAV"], os.environ["REF_TEXT"], "eigen opname"
    cw, ct = work / "stem.wav", work / "stem.txt"
    if cw.exists() and ct.exists():
        return str(cw), ct.read_text(encoding="utf-8").strip(), "echte Marokkaanse stem (" + os.environ.get("STEM", "F4") + ")"
    from huggingface_hub import HfApi, hf_hub_download

    api = HfApi()
    # 1. voorbeeldopnames in de modelrepo zelf
    try:
        files = api.list_repo_files(REPO)
    except Exception as e:  # noqa: BLE001
        print("Kan bestandenlijst van het model niet lezen:", e)
        files = []
    for spk in ("F4", "F1", "F3", "F2", "M2", "M1", "M3"):
        for f in files:
            if f.lower().endswith((".wav", ".flac", ".mp3")) and spk.lower() in pathlib.Path(f).stem.lower():
                print(f"Voorbeeldstem uit het model: {f} ({spk})")
                return hf_hub_download(REPO, f), GOLDEN[spk], f"spreker {spk} uit het model"
    # 2. een open dataset (sommige zijn afgeschermd; dan overslaan)
    try:
        r = _from_dataset(api, work)
        if r:
            return r
    except Exception as e:  # noqa: BLE001
        print("Dataset niet bruikbaar, overgeslagen:", str(e).splitlines()[0][:120])
    # 3. noodoplossing: Mouna (Edge) spreekt een bekende zin in als voorbeeldstem
    import subprocess
    text = GOLDEN["F4"]
    mp3 = work / "voorbeeld-mouna.mp3"
    subprocess.run(["/opt/darija/venv/bin/edge-tts", "--voice", "ar-MA-MounaNeural", "--text", text,
                    "--write-media", str(mp3)], check=True, capture_output=True)
    print("Voorbeeldstem: Mouna (alleen voor de klankkleur; de uitspraak komt van Habibi)")
    return str(mp3), text, "Mouna als voorbeeldstem (klankkleur)"


def _normalize(wav):
    """Zachte/fluisterende opnames op normaal volume brengen (Habibi doet het volume na)."""
    import subprocess
    tmp = wav.with_suffix(".norm.wav")
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-af",
                        "highpass=f=70,loudnorm=I=-18:TP=-1.5:LRA=11", "-ar", "24000", "-ac", "1", str(tmp)])
    if r.returncode == 0:
        tmp.replace(wav)


def _from_dataset(api, work):
    import pyarrow.parquet as pq
    import soundfile as sf
    from huggingface_hub import hf_hub_download

    for ds in ("atlasia/DODa-audio-dataset", "Jip7e/doda-darija-cosyvoice2"):
        dfiles = [f for f in api.list_repo_files(ds, repo_type="dataset") if f.endswith(".parquet")]
        for pf in sorted(dfiles):
            table = pq.read_table(hf_hub_download(ds, pf, repo_type="dataset"))
            cols = table.column_names
            audio_col = next((c for c in cols if "audio" in c.lower() or "wav" in c.lower()), None)
            if not audio_col:
                continue
            rows = table.slice(0, 400).to_pylist()

            def score(c):
                return sum(1 for r in rows[:50] if isinstance(r.get(c), str) and len(ARABIC.findall(r[c])) > 5)
            text_cols = sorted((c for c in cols if c != audio_col), key=score, reverse=True)
            if not text_cols or score(text_cols[0]) == 0:
                continue
            spk = os.environ.get("STEM", "F4")
            want = GOLDEN.get(spk, "")
            if "darija_Arab_new" in cols:
                text_cols = ["darija_Arab_new"] + [c for c in text_cols if c != "darija_Arab_new"]
                rows = table.to_pylist()
                hit = [r for r in rows if (r.get("darija_Arab_new") or "").strip() == want]
                rows = hit + rows if hit else []
            for r in rows:
                a, t = r.get(audio_col), r.get(text_cols[0])
                if not isinstance(a, dict) or not a.get("bytes") or not isinstance(t, str):
                    continue
                try:
                    data, sr = sf.read(io.BytesIO(a["bytes"]))
                except Exception:  # noqa: BLE001
                    continue
                if t.strip() == want or (3.5 <= len(data) / sr <= 6.0 and len(t.split()) >= 4):
                    ref = work / "stem.wav"
                    sf.write(ref, data, sr)
                    _normalize(ref)
                    (work / "stem.txt").write_text(t.strip(), encoding="utf-8")
                    print(f"Voorbeeldstem uit {ds}: {t}")
                    return str(ref), t.strip(), "echte Marokkaanse opname uit de trainingsdata"
    return None


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "/opt/darija/app/web/proef")
    web = pathlib.Path(os.environ.get("WEB_DIR", str(out.parent)))
    n = int(os.environ.get("N", "20"))
    out.mkdir(parents=True, exist_ok=True)
    sentences = pick_sentences(course_items(web), n)
    print(f"{len(sentences)} zinnen gekozen")
    if not sentences:
        sys.exit(f"Geen cursuszinnen gevonden in {web}")

    import soundfile as sf
    import torch
    from huggingface_hub import hf_hub_download
    from f5_tts.infer.utils_infer import infer_process, load_model, load_vocoder, preprocess_ref_audio_text
    from f5_tts.model import DiT

    torch.set_num_threads(os.cpu_count() or 4)
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    print("Model downloaden/laden (eerste keer ~1,3 GB)…")
    ckpt = hf_hub_download(REPO, "model_ema.safetensors")
    vocab = hf_hub_download(REPO, "vocab.txt")
    cfg = dict(dim=1024, depth=22, heads=16, ff_mult=2, text_dim=512, conv_layers=4)
    model = load_model(DiT, cfg, ckpt, vocab_file=vocab, device=dev)
    vocoder = load_vocoder("vocos", device=dev)

    # gedeelde voorbeeldstem: de nachtelijke taak gebruikt dezelfde (stem.wav/stem.txt)
    work = pathlib.Path(os.environ.get("HABIBI_DIR", "/opt/darija-habibi"))
    work.mkdir(parents=True, exist_ok=True)
    ref_wav, ref_text, ref_src = find_reference(work)
    ref_audio, ref_text = preprocess_ref_audio_text(ref_wav, ref_text)

    rows = []
    for i, (ar, lat, nl) in enumerate(sentences, 1):
        t0 = time.time()
        # eindteken + spatie: F5-TTS schat de lengte uit de tekst en kapt anders soms het eind af
        txt = ar.strip()
        if txt[-1] not in ".!?؟،":
            txt += "."
        wav, sr, _ = infer_process(ref_audio, ref_text, txt + " ", model, vocoder,
                                   nfe_step=int(os.environ.get("NFE", "24")), cfg_strength=2.0, sway_sampling_coef=-1.0,
                                   speed=SPEED, device=dev, show_info=lambda *a, **k: None)
        import numpy as np
        wav = np.concatenate([np.asarray(wav, dtype="float32"), np.zeros(int(sr * 0.35), dtype="float32")])
        fn = f"h{i:02d}.wav"
        sf.write(out / fn, wav, sr)
        sec = time.time() - t0
        print(f"  {i}/{len(sentences)}  {sec:4.1f} s  {lat}")
        rows.append((ar, lat, nl, fn, sec))

    STAMP = int(time.time())
    gem = sum(r[4] for r in rows) / max(1, len(rows))
    trs = "\n".join(
        f'<tr><td><b>{html.escape(lat)}</b><br><span class="ar">{html.escape(ar)}</span><br><small>{html.escape(nl)}</small></td>'
        f'<td><audio controls preload="none" src="{fn}?v={STAMP}"></audio></td>'
        f'<td><audio controls preload="none" src="../api/tts?t={urllib.parse.quote(ar)}"></audio></td></tr>'
        for ar, lat, nl, fn, _ in rows)
    (out / "index.html").write_text(f"""<!DOCTYPE html><html lang="nl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Stemproef Habibi vs Mouna</title>
<style>body{{font:16px/1.5 system-ui,sans-serif;margin:16px;color:#1b1640}}table{{border-collapse:collapse;width:100%}}
td,th{{border-bottom:1px solid #e4dffb;padding:8px;vertical-align:middle;text-align:start}}.ar{{font-size:20px;direction:rtl}}
audio{{width:150px}}small{{color:#6b6790}}</style></head><body>
<h1>Stemproef: Habibi (nieuw) en Mouna (nu)</h1>
<p>Laat je vrouw per zin luisteren: welke klinkt meer als echt Darija uit Larache?
Voorbeeldstem: {html.escape(ref_src)}. Gemiddeld {gem:.1f} seconden rekentijd per zin op deze server. Tempo {SPEED}.</p>
<table><tr><th>Zin</th><th>Habibi</th><th>Mouna</th></tr>
{trs}
</table></body></html>""", encoding="utf-8")
    (out / "resultaat.json").write_text(json.dumps({"gemiddeld_sec": gem, "zinnen": len(rows), "voorbeeld": ref_src}), encoding="utf-8")
    print(f"Klaar. Gemiddeld {gem:.1f} s per zin.")


if __name__ == "__main__":
    main()
