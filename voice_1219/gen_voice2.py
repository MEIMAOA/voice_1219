import json
import os
import pathlib
import subprocess
import sys
import time

sys.stdout.reconfigure(encoding="utf-8")
G = pathlib.Path(r"E:\GPT-SoVITS\GPT-SoVITS-v5-20261006")
DS = pathlib.Path(r"E:\GPT-SoVITS\dataset\voice_1219")
PUB = pathlib.Path(r"E:\RemoteMonitor\RhineLabUI\public\voice")
PUB.mkdir(parents=True, exist_ok=True)
RAW = DS / "voice_raw"
RAW.mkdir(exist_ok=True)

TITLES = {
    "MEIMAO-001": ("zero zero one", "Organization file.", "机构档案。", "meimao-a"),
    "MEIMAO-002": ("zero zero two", "Developer file.", "开发者档案。", "meimao-a"),
    "MEIMAO-003": ("zero zero three", "Member file: Lumu.", "成员档案：LUMU。", "meimao-a"),
    "MEIMAO-004": ("zero zero four", "FolderGuard. Folder access guard.", "FolderGuard，文件夹访问保护。", "products"),
    "MEIMAO-005": ("zero zero five", "Shutdown timer. System scheduler.", "ShutdownTimer，系统时序调度。", "products"),
    "MEIMAO-006": ("zero zero six", "SysKit. Windows toolbox.", "SysKit，Windows 系统工具箱。", "products"),
    "MEIMAO-007": ("zero zero seven", "Python toolbox. Desktop kit.", "python-toolbox，桌面工具箱。", "products"),
    "MEIMAO-008": ("zero zero eight", "FileProtectorGUI. Internal destructive test.", "FileProtectorGUI，内部破坏性测试程序。", "products"),
    "MEIMAO-009": ("zero zero nine", "Mascot rejection file.", "吉祥物否决记录。", "humor"),
    "MEIMAO-010": ("zero one zero", "Night watch log.", "夜班值守日志。", "humor"),
    "MEIMAO-011": ("zero one one", "Shutdown observation.", "关机定时器行为观察。", "humor"),
    "MEIMAO-012": ("zero one two", "Style guide, version four.", "文档规范第四版。", "humor"),
}
SECTION_EN = {"meimao-a": "Mei Mao A archive.", "products": "Product archive.", "humor": "Internal joke archive."}
SECTION_ZH = {"meimao-a": "分区：MEIMAO-A。", "products": "分区：产品档案。", "humor": "分区：内部玩笑档案。"}

NARRATION = {}
for rid, (num, title_en, title_zh, sec) in TITLES.items():
    restricted = rid in ("MEIMAO-003", "MEIMAO-008")
    lines = [
        ("Archive %s." % num, "档案 %s。" % rid[-3:]),
        (title_en, title_zh),
        (SECTION_EN[sec], SECTION_ZH[sec]),
    ]
    if restricted:
        lines += [
            ("Clearance: restricted.", "保密级别：限制级。"),
            ("This record is available only to the highest authority.", "本档案仅最高权限可查阅。"),
        ]
    else:
        lines += [
            ("Clearance: reference area.", "保密级别：参考区。"),
            ("Open the record to review the full file.", "打开档案查看完整内容。"),
        ]
    NARRATION[rid] = lines

NARRATION["welcome"] = [
    ("Welcome to Mei Mao A Analysis OS.", "欢迎使用 MEIMAO-A 分析系统。"),
    ("Internal database online. Session authorized.", "内部数据库已上线。会话已授权。"),
]
NARRATION["denied"] = [
    ("Access denied. This archive is restricted.", "访问被拒绝。该档案为限制级。"),
    ("Highest clearance is required.", "需要最高权限。"),
]

env = dict(os.environ, language="zh_CN", PYTHONIOENCODING="utf-8", TEMP=str(G / "TEMP"), TMP=str(G / "TEMP"))
os.environ.update(env)
os.chdir(str(G))
sys.path.insert(0, str(G))

import soundfile as sf
import numpy as np
from GPT_SoVITS.inference_webui import change_gpt_weights, change_sovits_weights, get_tts_wav

GPT = r"GPT_weights_v5turbo\rhinelab_visit-e10.ckpt"
SOVITS = r"SoVITS_weights_v5turbo\rhinelab_visit_e10_s230_l32.pth"
transcript = json.loads((DS / "transcript.json").read_text(encoding="utf-8"))
REF = str(DS / "clips" / transcript[0]["file"].split("/")[-1])
REF_TEXT = transcript[0]["text"]
print("REF:", pathlib.Path(REF).name, "|", REF_TEXT[:80], flush=True)

t0 = time.time()
change_gpt_weights(gpt_path=GPT)
change_sovits_weights(sovits_path=SOVITS)
print("weights loaded in %.1fs" % (time.time() - t0), flush=True)

subtitles = {}
for name, lines in NARRATION.items():
    chunks = []
    timing = []
    cursor = 0.0
    ok = True
    for en, zh in lines:
        results = list(
            get_tts_wav(
                ref_wav_path=REF,
                prompt_text=REF_TEXT,
                prompt_language="英文",
                text=en,
                text_language="英文",
                top_p=1,
                temperature=1,
            )
        )
        if not results:
            ok = False
            print("FAILED sentence", name, en, flush=True)
            break
        sr, audio = results[-1]
        audio = np.asarray(audio, dtype=np.float32)
        if audio.ndim > 1:
            audio = audio.mean(axis=1)
        dur = len(audio) / float(sr)
        chunks.append((sr, audio))
        timing.append({"start": round(cursor, 2), "end": round(cursor + dur, 2), "en": en, "zh": zh})
        cursor += dur + 0.24
    if not ok:
        continue
    sr = chunks[0][0]
    gap = np.zeros(int(sr * 0.24), dtype=np.float32)
    merged = []
    for i, (csr, audio) in enumerate(chunks):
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
    subtitles[name] = timing
    print("%-10s %5.1fs mp3=%d lines=%d" % (name, len(full) / sr, mp3.stat().st_size if mp3.exists() else 0, len(timing)), flush=True)

(PUB / "subtitles.json").write_text(json.dumps(subtitles, ensure_ascii=False, indent=1), encoding="utf-8")
print("subtitles.json written:", len(subtitles), "clips; total %.1fs" % (time.time() - t0), flush=True)
