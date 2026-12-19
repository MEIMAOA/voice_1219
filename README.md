# RhineLabUI 语音模型 v2（voice_1219）训练记录

素材：`E:\GPT-SoVITS\12月19日 (2).wav`（116.1 秒，英文旁白，44.1 kHz 立体声）

## 环境与工具

- 复用已修复的 GPT-SoVITS v5 整合包环境（py3.12 distutils、VCOMP140、cuDNN8 硬链接、funasr shim）；RTX 4060 8GB。
- ASR：**faster-whisper medium.en**（ctranslate2 3.24 兼容格式），从 ModelScope `pengzhendong/faster-whisper-medium.en` 下载（`models/faster-whisper-medium.en/`，约 1.53 GB）；116 秒音频 6 秒转写完成。
- 数据集：`clips/` 18 段 / 100.8 秒（2.4–7.5 秒/段），`voice_1219.list`（`wav|RhineLab|en|text`）；术语清洗（Rhinelab→Rhine Lab、tree mounds→Trimounts、Mulesis→Muelsyse、Sarya→Saria、high -tech→high-tech、R &D→R&D）。

## 训练（v5turbo LoRA，10 轮）

- 预处理：`prepare_1219.py`（1-get-text / 2-get-hubert-wav32k / 3-get-semantic，全部 exit 0，各 18 条）。
- SoVITS：`s2_train_v3_lora.py`，10 轮，batch 4，LoRA rank 32 → `SoVITS_weights_v5turbo/voice_1219_e10_s230_l32.pth`（204.6s）。
- GPT：`s1_train.py`，10 轮，batch 4，16-mixed → `GPT_weights_v5turbo/voice_1219-e10.ckpt`（57.5s）。
- **替换现有模型**：已把新权重覆盖到 `SoVITS_weights_v5turbo/rhinelab_visit_e10_s230_l32.pth` 与 `GPT_weights_v5turbo/rhinelab_visit-e10.ckpt`；旧权重备份在 `E:\GPT-SoVITS\dataset\rhinelab_visit\old_model_backup\`。

## 语音讲述重新生成

- `gen_voice2.py` 用新模型 + 新参考音（`clips/clip_001.wav` 及其 whisper 转写）逐句合成 14 段旁白（12 份档案 + welcome + denied，共 5 句/档案），句间 0.24s 静音拼接，记录每句起止时间 → `RhineLabUI/public/voice/*.mp3` 与 `subtitles.json`（英/中双语字幕行）。
