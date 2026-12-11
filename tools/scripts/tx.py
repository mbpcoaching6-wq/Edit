import sys, json, subprocess, numpy as np
from faster_whisper import WhisperModel
m = WhisperModel("small", device="cpu", compute_type="int8")
raw = subprocess.run(["ffmpeg","-v","error","-i",sys.argv[1],"-f","f32le","-ac","1","-ar","16000","-"],capture_output=True,check=True).stdout
audio = np.frombuffer(raw, np.float32)
segs, info = m.transcribe(audio, word_timestamps=True, vad_filter=False, language="en")
out = {"language": info.language, "duration": info.duration, "segments": []}
for s in segs:
    out["segments"].append({"start": s.start, "end": s.end, "text": s.text,
        "words": [{"w": w.word, "s": round(w.start,2), "e": round(w.end,2), "p": round(w.probability,2)} for w in s.words]})
json.dump(out, open(sys.argv[2], "w"), indent=1)
for s in out["segments"]:
    print(f'[{s["start"]:.2f}-{s["end"]:.2f}]{s["text"]}')
