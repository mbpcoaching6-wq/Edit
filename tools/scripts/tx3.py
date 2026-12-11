import sys, subprocess, numpy as np
from faster_whisper import WhisperModel
m = WhisperModel(sys.argv[1], device="cpu", compute_type="int8")
f=sys.argv[2]; off=float(sys.argv[3])
raw = subprocess.run(["ffmpeg","-v","error","-i",f,"-f","f32le","-ac","1","-ar","16000","-"],capture_output=True,check=True).stdout
segs,_ = m.transcribe(np.frombuffer(raw,np.float32), language="en", word_timestamps=True, beam_size=5)
print(' '.join(f"{w.word.strip()}[{w.start+off:.2f}-{w.end+off:.2f}]" for s in segs for w in s.words))
