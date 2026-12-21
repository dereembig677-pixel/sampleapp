"""Sound pass: voice (cleaned), music bed (looped, ducked under speech), sparse whooshes on scene changes.
usage: python3 -I build_audio.py voice_edit.wav music.mp3 timeline.json out_dir"""
import sys, json, subprocess, numpy as np
SR = 44100

def load(p):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", p, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()

def whoosh(dur=0.45, seed=0):
    rng = np.random.default_rng(seed); n = int(dur * SR)
    x = rng.standard_normal(n).astype(np.float32)
    # moving band-pass: one-pole low-pass with rising then falling cutoff
    t = np.linspace(0, 1, n); fc = 300 + 3500 * np.sin(np.pi * t) ** 2
    a = np.exp(-2 * np.pi * fc / SR); y = np.zeros(n, np.float32); s = 0.0
    for i in range(n):
        s = a[i] * s + (1 - a[i]) * x[i]; y[i] = s
    y = y - np.convolve(y, np.ones(64) / 64, "same")   # remove rumble
    env = np.sin(np.pi * t) ** 1.6
    y = y * env; y /= np.abs(y).max() + 1e-9
    pan = np.linspace(-0.4, 0.4, n)
    return np.stack([y * (1 - pan) / 1.4, y * (1 + pan) / 1.4], 1)

def main(voice_p, music_p, tl_p, outd):
    T = json.load(open(tl_p)); dur = T["duration"]; N = int(dur * SR)
    v = load(voice_p)
    # voice: 0.6 s pre-roll so the first frame is not mid-word, padded to full length
    pre = int(0.0 * SR)
    voice = np.zeros((N, 2), np.float32); voice[pre:pre + len(v)] = v[:N - pre]
    # music: loop with 3 s crossfades
    m = load(music_p); xf = int(3 * SR); out = m.copy()
    while len(out) < N:
        ramp = np.linspace(0, 1, xf)[:, None]
        out = np.concatenate([out[:-xf], out[-xf:] * (1 - ramp) + m[:xf] * ramp, m[xf:]])
    mus = out[:N]
    # ducking envelope from the voice (RMS, 50 ms), smooth attack/release
    mono = np.abs(voice).mean(1); hop = int(0.05 * SR)
    rms = np.sqrt(np.convolve(mono ** 2, np.ones(hop) / hop, "same"))
    speech = (rms > 10 ** (-40 / 20)).astype(np.float32)
    g = np.empty(N, np.float32); cur = 0.0
    att, rel = 1 - np.exp(-1 / (0.08 * SR)), 1 - np.exp(-1 / (0.6 * SR))
    for i in range(0, N, 64):
        target = speech[i]; k = att if target > cur else rel
        cur += (target - cur) * (1 - (1 - k) ** 64); g[i:i + 64] = cur
    music_gain = 10 ** (-16 / 20) * (1 - g * (1 - 10 ** (-7 / 20)))   # bed -16 dB, ducked a further 7 dB under speech (~23 dB under the voice)
    t = np.arange(N) / SR
    fade = np.clip(t / 1.5, 0, 1) * np.clip((dur - t) / 2.5, 0, 1)
    mus = mus * (music_gain * fade)[:, None]
    # sfx: whoosh on every scene change (skip first), slightly louder on chapters
    sfx = np.zeros((N, 2), np.float32)
    for i, sc in enumerate(T["scenes"][1:], 1):
        w = whoosh(0.5 if sc["type"] == "chapter" else 0.4, seed=i)
        st = int((sc["s"] - 0.15) * SR); lvl = 10 ** ((-24 if sc["type"] == "chapter" else -30) / 20)
        e = min(N, st + len(w)); sfx[st:e] += w[:e - st] * lvl
    mix = voice + mus + sfx
    mix.astype(np.float32).tofile(f"{outd}/mix.f32")
    print("mixed", round(dur, 2), "s; peak", round(float(np.abs(mix).max()), 3))

if __name__ == "__main__":
    main(*sys.argv[1:5])
