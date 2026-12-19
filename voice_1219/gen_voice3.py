import json
import os
import pathlib
import subprocess
import sys
import time

import numpy as np
import soundfile as sf

sys.stdout.reconfigure(encoding="utf-8")
G = pathlib.Path(r"E:\GPT-SoVITS\GPT-SoVITS-v5-20261006")
DS = pathlib.Path(r"E:\GPT-SoVITS\dataset\voice_1219")
PUB = pathlib.Path(r"E:\RemoteMonitor\RhineLabUI\public\voice")
PUB.mkdir(parents=True, exist_ok=True)
RAW = DS / "voice_raw"
RAW.mkdir(exist_ok=True)
VIDEO = pathlib.Path(r"E:\GPT-SoVITS\《明日方舟》特别映像 [莱茵生命：访问]_1080P.mp4")

# ---- 1. boot animation audio extracted from the video ----------------------
# App boot runs from app time 0 to 35s; source time = app time + 5s and the
# animation is rendered from 1.76s (source 6.76s) -> audio window 6.76..40.0s.
subprocess.run(
    ["ffmpeg", "-y", "-v", "error", "-ss", "6.76", "-t", "33.24", "-i", str(VIDEO), "-vn",
     "-af", "loudnorm=I=-18:TP=-1.5:LRA=11", "-ar", "44100", "-ac", "1", "-codec:a", "libmp3lame", "-q:a", "4", str(PUB / "boot.mp3")],
    capture_output=True,
)
print("boot.mp3:", (PUB / "boot.mp3").stat().st_size if (PUB / "boot.mp3").exists() else 0, flush=True)

# ---- 2. abstract narrations (English voice, Chinese subtitle lines) -------
script = json.loads((DS / "abstract_script.json").read_text(encoding="utf-8"))
records = script["records"]
denied_lines = script["denied"]
for old in ("welcome.mp3", "welcome.wav"):
    for base in (PUB, RAW):
        q = base / old
        if q.exists():
            q.unlink()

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
print("weights loaded in %.1fs" % (time.time() - t0), flush=True)


def synth_segment(text: str):
    parts = list(get_tts_wav(ref_wav_path=REF, prompt_text=REF_TEXT, prompt_language="英文", text=text, text_language="英文", top_p=1, temperature=1))
    if not parts:
        return None, None
    sr = parts[0][0]
    gap = np.zeros(int(sr * 0.12), dtype=np.float32)
    pieces = []
    for i, (psr, audio) in enumerate(parts):
        audio = np.asarray(audio, dtype=np.float32)
        if audio.ndim > 1:
            audio = audio.mean(axis=1)
        if i:
            pieces.append(gap)
        pieces.append(audio)
    return sr, np.concatenate(pieces)


def build_clip(name: str, segments):
    out_chunks = []
    timing = []
    cursor = 0.0
    sr = None
    for seg in segments:
        csr, audio = synth_segment(seg["en"])
        if audio is None:
            print("FAILED", name, seg["en"][:40], flush=True)
            return False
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
    wav_path = RAW / (name + ".wav")
    sf.write(str(wav_path), full, sr)
    mp3 = PUB / (name + ".mp3")
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(wav_path), "-af", "loudnorm=I=-18:TP=-1.5:LRA=11", "-ar", "44100", "-ac", "1", "-codec:a", "libmp3lame", "-q:a", "4", str(mp3)],
        capture_output=True,
    )
    print("%-10s %6.1fs lines=%d mp3=%d" % (name, len(full) / sr, len(timing), mp3.stat().st_size if mp3.exists() else 0), flush=True)
    return timing


subtitles = {}
for rid, segments in records.items():
    timing = build_clip(rid, segments)
    if timing:
        subtitles[rid] = timing
timing = build_clip("denied", denied_lines)
if timing:
    subtitles["denied"] = timing
(PUB / "subtitles.json").write_text(json.dumps(subtitles, ensure_ascii=False, indent=1), encoding="utf-8")
print("subtitles.json:", len(subtitles), "clips; total %.1fs" % (time.time() - t0), flush=True)
