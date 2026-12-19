import json
import os
import pathlib
import re
import subprocess
import sys
import time

import numpy as np
import soundfile as sf

sys.stdout.reconfigure(encoding="utf-8")
G = pathlib.Path(r"E:\GPT-SoVITS\GPT-SoVITS-v5-20261006")
DS = pathlib.Path(r"E:\GPT-SoVITS\dataset\voice_1219")
PUB = pathlib.Path(r"E:\RemoteMonitor\RhineLabUI\public\voice")
RAW = DS / "voice_raw"
IDS = ["MEIMAO-009", "MEIMAO-010", "MEIMAO-011", "MEIMAO-012"]

script = json.loads((DS / "abstract_script.json").read_text(encoding="utf-8"))
subs_path = PUB / "subtitles.json"
subtitles = json.loads(subs_path.read_text(encoding="utf-8"))

env = dict(os.environ, language="zh_CN", PYTHONIOENCODING="utf-8", TEMP=str(G / "TEMP"), TMP=str(G / "TEMP"))
os.environ.update(env)
os.chdir(str(G))
sys.path.insert(0, str(G))
from GPT_SoVITS.inference_webui import change_gpt_weights, change_sovits_weights, get_tts_wav

transcript = json.loads((DS / "transcript.json").read_text(encoding="utf-8"))
REF = str(DS / "clips" / transcript[0]["file"].split("/")[-1])
REF_TEXT = transcript[0]["text"]
t0 = time.time()
change_gpt_weights(gpt_path=r"GPT_weights_v5turbo\rhinelab_visit-e10.ckpt")
change_sovits_weights(sovits_path=r"SoVITS_weights_v5turbo\rhinelab_visit_e10_s230_l32.pth")


def split_en(text: str):
    parts = [p.strip() for p in re.split(r"(?<=[.!?;:])\s+", text) if p.strip()]
    chunks = []
    for part in parts:
        words = part.split()
        if len(words) <= 20:
            chunks.append(part)
            continue
        buf = []
        for word in words:
            buf.append(word)
            if len(buf) >= 18:
                chunks.append(" ".join(buf))
                buf = []
        if buf:
            chunks.append(" ".join(buf))
    merged = []
    for chunk in chunks:
        if merged and len((merged[-1] + " " + chunk).split()) <= 22:
            merged[-1] = merged[-1] + " " + chunk
        else:
            merged.append(chunk)
    return merged or [text]


def synth_text(text: str):
    sr = None
    out = []
    gap = None
    for chunk in split_en(text):
        parts = list(get_tts_wav(ref_wav_path=REF, prompt_text=REF_TEXT, prompt_language="英文", text=chunk, text_language="英文", top_p=1, temperature=1))
        if not parts:
            continue
        for psr, audio in parts:
            sr = psr
            audio = np.asarray(audio, dtype=np.float32)
            if audio.ndim > 1:
                audio = audio.mean(axis=1)
            if gap is None:
                gap = np.zeros(int(psr * 0.10), dtype=np.float32)
            elif out:
                out.append(gap)
            out.append(audio)
    if not out:
        return None, None
    return sr, np.concatenate(out)


for rid in IDS:
    segments = script["records"][rid]
    out_chunks = []
    timing = []
    cursor = 0.0
    sr = None
    for seg in segments:
        csr, audio = synth_text(seg["en"])
        if audio is None:
            print("FAILED", rid, flush=True)
            continue
        sr = csr
        dur = len(audio) / float(sr)
        timing.append({"start": round(cursor, 2), "end": round(cursor + dur, 2), "zh": seg["zh"]})
        out_chunks.append(audio)
        cursor += dur + 0.26
    gap = np.zeros(int(sr * 0.26), dtype=np.float32)
    merged = []
    for i, audio in enumerate(out_chunks):
        if i:
            merged.append(gap)
        merged.append(audio)
    full = np.concatenate(merged)
    peak = float(np.max(np.abs(full))) if len(full) else 1.0
    if peak > 0.0001:
        full = full * (0.95 / peak)
    wav_path = RAW / (rid + ".wav")
    sf.write(str(wav_path), full, sr)
    mp3 = PUB / (rid + ".mp3")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(wav_path), "-af", "loudnorm=I=-18:TP=-1.5:LRA=11", "-ar", "44100", "-ac", "1", "-codec:a", "libmp3lame", "-q:a", "4", str(mp3)], capture_output=True)
    subtitles[rid] = timing
    words = sum(len(s["en"].split()) for s in segments)
    print("%-10s %6.1fs lines=%d words=%d wps=%.2f mp3=%d" % (rid, len(full) / sr, len(timing), words, words / max(0.1, len(full) / sr), mp3.stat().st_size if mp3.exists() else 0), flush=True)
subs_path.write_text(json.dumps(subtitles, ensure_ascii=False, indent=1), encoding="utf-8")
print("departments audio done in %.1fs" % (time.time() - t0), flush=True)
