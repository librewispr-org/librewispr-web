"""Reads the meeting out. say.py KOKORO_FOLDER"""
import json, wave, sys
from pathlib import Path
import numpy as np, sherpa_onnx as so
sys.path.insert(0, str(Path(__file__).parent))
from story import CAST, LINES
d = Path(sys.argv[1]); out = Path(__file__).parent / "say"; out.mkdir(exist_ok=True)  # the folder of sherpa-onnx's kokoro-multi-lang-v1_0
# Two words that its list doesn't have. It leaves out what it doesn't know.
(out / "lexicon.txt").write_text("debian d ˈ ɛ b i ə n\ntranslators t ɹ æ n s l ˈ A T ɚ z\n" + (d / "lexicon-us-en.txt").read_text())
tts = so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(num_threads=4, kokoro=so.OfflineTtsKokoroModelConfig(model=str(d / "model.onnx"), voices=str(d / "voices.bin"), tokens=str(d / "tokens.txt"), data_dir=str(d / "espeak-ng-data"), dict_dir=str(d / "dict"), lexicon=f"{out}/lexicon.txt,{d}/lexicon-zh.txt"))))
at, plan = 0.0, []
for i, (who, text, gap, slide) in enumerate(LINES):
    sid, speed = CAST[who]
    a = tts.generate(text, sid=sid, speed=speed); x = np.array(a.samples); loud = np.flatnonzero(np.abs(x) > 0.01)
    x = x[max(0, loud[0] - 800):loud[-1] + 2400]; x = x / np.sqrt((x ** 2).mean()) * 0.09; x = np.clip(x, -0.95, 0.95)
    with wave.open(str(out / f"{i}.wav"), "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(a.sample_rate); f.writeframes((x * 32767).astype("<i2").tobytes())
    at += gap; plan.append({"who": who, "text": text, "slide": slide, "at": round(at, 2), "seconds": round(len(x) / a.sample_rate, 2)}); at += len(x) / a.sample_rate
(out / "plan.json").write_text(json.dumps(plan, indent=1)); print(round(at, 1), "s"); [print(p["at"], p["seconds"], p["who"], p["text"][:60]) for p in plan]
