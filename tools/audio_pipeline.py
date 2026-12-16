#!/usr/bin/env python3
"""Generate local Kokoro narration and Whisper word-timed ASS subtitles."""
import argparse, json, os, subprocess, urllib.request
from pathlib import Path

MODEL_DIR = Path("models/kokoro")
MODEL_DIR.mkdir(parents=True, exist_ok=True)
FILES = {
    "kokoro-v1.0.onnx": "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx",
    "voices-v1.0.bin": "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin",
}

def download_models():
    for name, url in FILES.items():
        target = MODEL_DIR / name
        if not target.exists() or target.stat().st_size < 1_000_000:
            print(f"Downloading {name}", flush=True)
            urllib.request.urlretrieve(url, target)

def ass_time(seconds):
    cs = max(0, round(seconds * 100))
    return f"{cs // 360000}:{(cs // 6000) % 60:02d}:{(cs // 100) % 60:02d}.{cs % 100:02d}"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode", default="content/episodes/the-girl-who-was-mailed")
    ap.add_argument("--output", default="output")
    args = ap.parse_args()
    out = Path(args.output); out.mkdir(parents=True, exist_ok=True)
    ep = Path(args.episode)
    text = (ep / "narration.txt").read_text(encoding="utf-8").strip()
    download_models()

    import numpy as np
    from scipy.io import wavfile
    from kokoro_onnx import Kokoro
    kokoro = Kokoro(str(MODEL_DIR / "kokoro-v1.0.onnx"), str(MODEL_DIR / "voices-v1.0.bin"))
    audio, sample_rate = kokoro.create(text, voice="am_michael", speed=1.05, lang="en-us")
    audio = np.asarray(audio, dtype=np.float32)
    wav_path = out / "narration.wav"
    wavfile.write(str(wav_path), int(sample_rate), audio)

    from faster_whisper import WhisperModel
    model = WhisperModel("small.en", device="cpu", compute_type="int8")
    segments, _ = model.transcribe(str(wav_path), word_timestamps=True, vad_filter=False)
    words = []
    for seg in segments:
        for w in (seg.words or []):
            token = w.word.strip()
            if token:
                words.append((float(w.start), float(w.end), token))
    if not words:
        raise RuntimeError("Whisper returned no word timestamps")

    ass = [
        "[Script Info]", "ScriptType: v4.00+", "PlayResX: 540", "PlayResY: 960",
        "WrapStyle: 2", "ScaledBorderAndShadow: yes", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        "Style: Default,DejaVu Sans,48,&H00FFFFFF,&H0000FFFF,&H00101010,&H80000000,-1,0,0,0,100,100,0,0,1,3,1,2,35,35,105,1",
        "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"
    ]
    for start, end, word in words:
        safe = word.replace("{", r"\{").replace("}", r"\}")
        ass.append(f"Dialogue: 0,{ass_time(start)},{ass_time(max(end, start+0.08))},Default,,0,0,0,,{safe}")
    (out / "subtitles.ass").write_text("\n".join(ass) + "\n", encoding="utf-8")
    (out / "word_timings.json").write_text(json.dumps(
        [{"start": s, "end": e, "word": w} for s,e,w in words], indent=2), encoding="utf-8")
    print(f"VOICE_OK sample_rate={sample_rate} duration={len(audio)/sample_rate:.2f}s")
    print(f"WHISPER_OK words={len(words)}")
if __name__ == "__main__":
    main()
