import numpy as np, soundfile as sf, sys
sys.path.insert(0, "/tmp/work")
from render import TL, TOTAL, LEAD

SR = 48000
N = int(TOTAL * SR) + SR
voice = np.zeros(N)
for name, st, d, _ in TL:
    s, sr = sf.read(f"/tmp/work/audio/{name}.wav")
    if s.ndim > 1: s = s.mean(1)
    # resample 24k -> 48k (linear)
    x = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
    i = int((st + LEAD) * SR)
    voice[i:i + len(x)] += x[:N - i]
voice /= max(1e-6, np.abs(voice).max()); voice *= 0.89

# ambient pad: Am - F - C - G, 8s per chord
t = np.arange(N) / SR
def note(m): return 440 * 2 ** ((m - 69) / 12)
chords = [[57, 60, 64, 69], [53, 57, 60, 65], [48, 55, 60, 64], [55, 59, 62, 67]]
pad = np.zeros(N)
seg = 8.0
for ci in range(int(TOTAL / seg) + 2):
    ch = chords[ci % 4]
    a, b = int(ci * seg * SR), int((ci * seg + seg + 2) * SR)
    if a >= N: break
    b = min(b, N); tt = t[a:b] - ci * seg
    env = np.minimum(1, tt / 2.0) * np.minimum(1, np.maximum(0, (seg + 2 - tt) / 2.0))
    for m in ch:
        f = note(m)
        for det in (-0.15, 0.15):
            pad[a:b] += env * (np.sin(2 * np.pi * (f + det) * tt) + 0.25 * np.sin(2 * np.pi * 2 * (f + det) * tt))
    # bass
    pad[a:b] += env * 0.8 * np.sin(2 * np.pi * note(ch[0] - 12) * tt)
# gentle shimmer arpeggio
arp = np.zeros(N)
step = 0.5
for k in range(int(TOTAL / step)):
    ch = chords[int(k * step / seg) % 4]
    m = ch[k % 4] + 12
    a = int(k * step * SR); L = int(1.2 * SR)
    if a + L > N: break
    tt = np.arange(L) / SR
    arp[a:a + L] += np.exp(-tt * 4) * np.sin(2 * np.pi * note(m) * tt)
music = pad / np.abs(pad).max() * 0.6 + arp / np.abs(arp).max() * 0.18
# fade in/out
fade = np.minimum(1, t / 2.0) * np.clip((TOTAL - t) / 4.0, 0, 1)
music *= fade
# duck under voice
envv = np.convolve(np.abs(voice), np.ones(int(0.3 * SR)) / (0.3 * SR), mode="same")
duck = 1 - 0.55 * np.clip(envv * 8, 0, 1)
mix = voice + music * 0.16 * duck
mix /= max(1, np.abs(mix).max() / 0.95)
sf.write("/tmp/work/mix.wav", np.stack([mix, mix], 1)[: int(TOTAL * SR)], SR)
print("ok", TOTAL)
