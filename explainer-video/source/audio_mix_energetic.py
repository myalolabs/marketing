"""Energetic high-tech soundtrack: 120 BPM electronic bed, risers into scene cuts, impacts on cuts,
voice with presence EQ + compression. Writes /tmp/work/mix.wav."""
import numpy as np, soundfile as sf, sys
from scipy import signal
sys.path.insert(0, "/tmp/work")
from render import TL, TOTAL, LEAD, BEAT

SR = 48000
N = int((TOTAL + 1) * SR)
rng = np.random.default_rng(1)
def note(m): return 440 * 2 ** ((m - 69) / 12)
def sec(x): return int(x * SR)
def lp(x, f, o=2): return signal.sosfilt(signal.butter(o, f, "low", fs=SR, output="sos"), x)
def hp(x, f, o=2): return signal.sosfilt(signal.butter(o, f, "high", fs=SR, output="sos"), x)
def bp(x, a, b, o=2): return signal.sosfilt(signal.butter(o, [a, b], "band", fs=SR, output="sos"), x)
def add(buf, x, t0, g=1.0):
    i = sec(t0)
    if i >= len(buf): return
    x = x[: len(buf) - i]; buf[i:i + len(x)] += g * x
def saw(f, n, det=(0,)):
    t = np.arange(n) / SR
    return sum(2 * ((t * f * (1 + d) + rng.random()) % 1) - 1 for d in det) / len(det)

# ---- section energy per scene (0 = off) ----
#           kick  hats  bass  arp   pad
LEVEL = {"hook":     (0, 0.5, 0, 1, 1), "problem": (0.6, 0.6, 0.7, 0, 1), "reveal": (1, 1, 1, 1, 1),
         "plugin":   (1, 1, 1, 1, 1), "years": (1, 1, 1, 1, 1), "layers": (1, 1, 1, 1, 1),
         "fill":     (1, 1, 1, 1, 1), "learns": (1, 1, 1, 1, 1), "humanoid": (1, 1, 1, 1, 1),
         "legacy":   (0, 0.3, 0.6, 1, 1), "close": (1, 1, 1, 1, 1)}
def level_at(t, idx):
    for name, st, d, _ in TL:
        if st <= t < st + d:
            if name == "close" and t > st + 3.5: return 0.0  # let the ending ring out
            return LEVEL[name][idx]
    return 0.0

chords = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]  # Am F C G, 2 bars each
def chord_at(t): return chords[int(t // 4.0) % 4]

kick_buf, hat_buf, clap_buf, bass_buf, arp_buf, pad_buf = (np.zeros(N) for _ in range(6))
# kick
kl = sec(0.4); tk = np.arange(kl) / SR
kick = np.sin(2 * np.pi * np.cumsum(45 + 110 * np.exp(-tk * 30)) / SR) * np.exp(-tk * 9)
kick += 0.3 * hp(rng.standard_normal(kl), 3000) * np.exp(-tk * 300)
nbeats = int(TOTAL / BEAT)
side = np.ones(N)
for b in range(nbeats):
    t = b * BEAT
    g = level_at(t, 0)
    if g > 0:
        add(kick_buf, kick, t, g)
        # sidechain pump
        i = sec(t); L = min(sec(BEAT), N - i)
        side[i:i + L] = np.minimum(side[i:i + L], 1 - 0.6 * g * np.exp(-np.arange(L) / SR * 8))
        if b % 2 == 1:
            cl = sec(0.25); tc = np.arange(cl) / SR
            add(clap_buf, bp(rng.standard_normal(cl), 900, 5000) * np.exp(-tc * 18), t, 0.5 * g)
    for half in (0.0, 0.25):  # 8th-note hats, accent offbeat
        g = level_at(t + half, 1)
        if g > 0:
            hl = sec(0.06); th = np.arange(hl) / SR
            add(hat_buf, hp(rng.standard_normal(hl), 7000) * np.exp(-th * 70), t + half, g * (1.0 if half else 0.45))
    # offbeat bass
    g = level_at(t + 0.25, 2)
    if g > 0:
        f = note(chord_at(t)[0] - 24)
        bl = sec(0.22); tb = np.arange(bl) / SR
        add(bass_buf, lp(saw(f, bl, (0, 0.004)), 600) * np.minimum(1, tb * 200) * np.exp(-tb * 6), t + 0.25, g)
# 16th arp
step = BEAT / 4
pattern = [0, 1, 2, 1, 0, 2, 1, 2]
for k in range(int(TOTAL / step)):
    t = k * step
    g = level_at(t, 3)
    if g <= 0: continue
    ch = chord_at(t)
    m = ch[pattern[k % 8]] + (12 if (k // 8) % 2 else 24)
    al = sec(0.18); ta = np.arange(al) / SR
    x = lp(saw(note(m), al, (0, 0.006)), 3500) * np.exp(-ta * 22)
    add(arp_buf, x, t, g * 0.8)
# arp ping-pong-ish delay (3/16)
d = sec(step * 3)
arp_buf[d:] += 0.35 * arp_buf[:-d]
# pad: detuned saws per 4s chord, lowpassed
for c in range(int(TOTAL / 4.0) + 1):
    t0 = c * 4.0
    g = level_at(t0 + 0.1, 4)
    if g <= 0: continue
    pl = sec(4.4); tp = np.arange(pl) / SR
    env = np.minimum(1, tp / 0.3) * np.clip((4.4 - tp) / 0.4, 0, 1)
    x = sum(saw(note(m), pl, (-0.003, 0, 0.003)) for m in chord_at(t0)) + saw(note(chord_at(t0)[0] + 12), pl, (-0.002, 0.002))
    add(pad_buf, lp(x, 1800) * env, t0, g)

# ---- transition FX ----
fx = np.zeros(N)
def riser(dur):
    n = sec(dur); x = rng.standard_normal(n)
    out = np.zeros(n); chunks = 40
    for i in range(chunks):
        a, b = i * n // chunks, (i + 1) * n // chunks
        f = 300 * (12000 / 300) ** (i / chunks)
        out[a:b] = bp(x[max(0, a - 2000):b], f * 0.7, min(f * 1.3, 20000))[-(b - a):]
    return out * np.linspace(0, 1, n) ** 2
def impact():
    n = sec(1.6); t = np.arange(n) / SR
    boom = np.sin(2 * np.pi * np.cumsum(38 + 60 * np.exp(-t * 12)) / SR) * np.exp(-t * 3.0)
    crash = hp(rng.standard_normal(n), 4000) * np.exp(-t * 4) * 0.35
    return boom + crash
def swoosh():
    n = sec(0.45); t = np.arange(n) / SR
    return bp(rng.standard_normal(n), 800, 6000) * np.sin(np.pi * t / t[-1]) ** 2
big = {"reveal", "plugin", "humanoid", "close"}
for name, st, d, _ in TL:
    if st == 0: continue
    if name in big:
        r = riser(1.5); add(fx, r, st - 1.5, 0.35)
        add(fx, impact(), st, 0.9 if name != "close" else 1.1)
    else:
        add(fx, swoosh(), st - 0.3, 0.4)
# little UI "blips" on the 100-year grid for a techy feel
for name, st, d, _ in TL:
    if name == "years":
        for n_ in range(0, 100, 5):
            t = st + (0.6 + n_ * 0.045) * d / (0.7 + 9.237 + 1.0) * 1.0
            bl = sec(0.05); tb = np.arange(bl) / SR
            add(fx, np.sin(2 * np.pi * (1800 + n_ * 15) * tb) * np.exp(-tb * 60), t, 0.12)

def norm(x): return x / (np.abs(x).max() + 1e-9)
music = (0.9 * norm(kick_buf) + 0.35 * norm(clap_buf) + 0.22 * norm(hat_buf) + 0.55 * norm(bass_buf)
         + 0.32 * norm(arp_buf) + 0.30 * norm(pad_buf) * side)
music = norm(music)
fx = norm(fx) * 0.9
t = np.arange(N) / SR
music *= np.minimum(1, t / 0.5) * np.clip((TOTAL - t) / 3.0, 0, 1)

# ---- voice ----
voice = np.zeros(N)
for name, st, d, _ in TL:
    s, sr = sf.read(f"/tmp/work/audio/{name}.wav")
    if s.ndim > 1: s = s.mean(1)
    x = signal.resample_poly(s, SR, sr)
    add(voice, x, st + LEAD)
voice = hp(voice, 90)
voice = voice + 0.5 * bp(voice, 2500, 6000)        # presence lift
env = np.sqrt(lp(voice ** 2, 20, 1).clip(0) + 1e-9)
thr = 0.6 * env.max() * 0.3
gain = np.where(env > thr, (thr / env) ** 0.5, 1.0)  # ~2:1 compression above threshold
voice = norm(voice * lp(gain, 30, 1))

venv = lp(np.abs(voice), 8, 1); venv /= venv.max()
duck = 1 - 0.4 * np.clip(venv * 4, 0, 1)
mix = voice * 1.0 + music * 0.26 * duck + fx * 0.5 * (1 - 0.4 * np.clip(venv * 4, 0, 1))
mix = np.tanh(mix * 1.1) / np.tanh(1.1)  # gentle limiter
mix = mix[: int(TOTAL * SR)]
sf.write("/tmp/work/mix.wav", np.stack([mix, mix], 1), SR)
sf.write("/tmp/work/music_only.wav", np.stack([music + fx * 0.5] * 2, 1)[: int(TOTAL * SR)] * 0.8, SR)
print("ok", TOTAL)
