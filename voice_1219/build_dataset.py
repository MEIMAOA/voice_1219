import json
import pathlib
import sys
import time

import numpy as np
import soundfile as sf

sys.stdout.reconfigure(encoding="utf-8")
DS = pathlib.Path(r"E:\GPT-SoVITS\dataset\voice_1219")
RAW = DS / "raw32k.wav"
CLIPS = DS / "clips"
CLIPS.mkdir(parents=True, exist_ok=True)
for old in CLIPS.glob("*.wav"):
    old.unlink()

from faster_whisper import WhisperModel

MODEL = DS / "models" / "faster-whisper-medium.en"
t0 = time.time()
model = WhisperModel(str(MODEL), device="cuda", compute_type="float16")
print("model ready in %.1fs" % (time.time() - t0), flush=True)

t1 = time.time()
segments, info = model.transcribe(
    str(DS / "raw16k.wav"),
    language="en",
    vad_filter=True,
    vad_parameters=dict(min_silence_duration_ms=300, speech_pad_ms=150),
    word_timestamps=True,
    condition_on_previous_text=False,
    beam_size=5,
    initial_prompt="Rhine Lab, Rhine, Originium, Oripathy, Columbia, Trimounts, Muelsyse, Joyce Moore, FileProtectorGUI, MEIMAO-A, Analysis OS.",
)
words = []
for seg in segments:
    for w in seg.words or []:
        piece = w.word.strip()
        if piece:
            words.append({"start": float(w.start), "end": float(w.end), "text": piece})
print("transcribed %d words in %.1fs, duration %.1fs" % (len(words), time.time() - t1, info.duration), flush=True)

breaks = ".!?;:"
groups = []
cur = []


def flush():
    global cur
    if cur:
        groups.append(cur)
        cur = []


for w in words:
    if not cur:
        cur = [w]
        continue
    span = w["end"] - cur[0]["start"]
    gap = w["start"] - cur[-1]["end"]
    prev = cur[-1]["text"]
    if span > 7.6 or gap > 0.65 or (prev and prev[-1] in breaks and span > 1.8):
        flush()
        cur = [w]
    else:
        cur.append(w)
flush()
audio, sr = sf.read(str(RAW), dtype="float32")
if audio.ndim > 1:
    audio = audio.mean(axis=1)
clips = []
idx = 0
for grp in groups:
    start = max(0.0, grp[0]["start"] - 0.10)
    end = min(len(audio) / sr, grp[-1]["end"] + 0.16)
    dur = end - start
    text = " ".join(w["text"] for w in grp).strip()
    for a, b in [("Rhinelab", "Rhine Lab"), ("RyneLab", "Rhine Lab"), ("tree mounds", "Trimounts"), ("Tree mounds", "Trimounts")]:
        text = text.replace(a, b)
    words_n = text.split()
    if dur < 1.4 or dur > 10.0 or len(words_n) < 4:
        continue
    idx += 1
    name = "clip_%03d.wav" % idx
    seg = audio[int(start * sr): int(end * sr)]
    peak = float(np.max(np.abs(seg))) if len(seg) else 0.0
    if peak > 0.0001:
        seg = seg * (0.95 / peak)
    sf.write(str(CLIPS / name), seg, sr, subtype="PCM_16")
    clips.append({"file": name, "text": text, "start": round(start, 2), "end": round(end, 2), "dur": round(dur, 2)})

(DS / "transcript.json").write_text(json.dumps(clips, ensure_ascii=False, indent=1), encoding="utf-8")
lines = ["%s|RhineLab|en|%s" % (str(CLIPS / c["file"]).replace("\\", "/"), c["text"]) for c in clips]
(DS / "voice_1219.list").write_text("\n".join(lines) + "\n", encoding="utf-8")
total = sum(c["dur"] for c in clips)
print("clips:", len(clips), "total %.1fs" % total, flush=True)
for c in clips:
    print(" %4.2fs %s" % (c["dur"], c["text"][:110]), flush=True)
print("list:", DS / "voice_1219.list", flush=True)
