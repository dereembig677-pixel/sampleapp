"""Audio mix: cleaned voice following the EDL + SFX + music beds (ducked) -> loudness-normalised master.
usage: python mix.py <raw.mp4> <sfxdir> <musicdir> <out.wav>
"""
import sys, json, subprocess, numpy as np

RAW, SFXD, MUSD, OUT = sys.argv[1:5]
SR = 48000
EDL = json.load(open('edl3.json')); META = json.load(open('meta3.json')); SFX = json.load(open('sfx3.json'))
TOTAL = META['total'] + 3.5
N = int(TOTAL * SR) + SR

def load(path, ch=2, af=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', path]
    if af: cmd += ['-af', af]
    cmd += ['-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-']
    a = np.frombuffer(subprocess.run(cmd, stdout=subprocess.PIPE, check=True).stdout, np.float32)
    return a.reshape(-1, ch).copy()

# ---------- voice: denoise road rumble, presence, gentle compression ----------
VOICE_AF = ("highpass=f=95,lowpass=f=12500,afftdn=nr=12:nf=-32:tn=1,"
            "equalizer=f=220:t=q:w=1.2:g=-2,equalizer=f=3200:t=q:w=1.0:g=2.5,"
            "acompressor=threshold=-22dB:ratio=3:attack=8:release=160:makeup=3,alimiter=limit=0.95")
voice_src = load(RAW, 1, VOICE_AF)[:, 0]
voice = np.zeros(N, np.float32)
fade = int(0.012 * SR)
for e in EDL:
    if e['mute']: continue
    o0 = int(round(e['o_in'] * SR)); n = int(round((e['o_out'] - e['o_in']) * SR))
    a0 = int(round(e['a_in'] * SR)); seg = voice_src[a0:a0 + n].copy()
    if len(seg) < n: seg = np.pad(seg, (0, n - len(seg)))
    seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
    voice[o0:o0 + n] += seg
# end hold: voice silent

# ---------- SFX ----------
MAP = {  # v2: soft, warm, short sounds only (no beeps / hits / error tones)
    'whoosh_soft': ('mx_whoosh/Smooth Like A Butter Whoosh.wav', 'peak', 1.2),
    'whoosh_cine': ('mx_whoosh/Slow And Smooth Whoosh .wav', 'peak', 1.6),
    'scene_in': ('mx_whoosh/Cinematic Mediam Whoosh.wav', 'peak', 1.4),
    'scene_out': ('mx_whoosh/Simple Whoosh.wav', 'peak', 1.0),
    'pop_soft': ('mx_pop/Slow And Smooth Pop.wav', 'onset', 0.6),
    'pop_glass': ('mx_pop/Premium And Smooth Pop.wav', 'onset', 0.6),
    'pop_tiny': ('mx_pop/Smooth Pop.wav', 'onset', 0.4),
    'click_soft': ('mx_clicks/Cinematic Click.wav', 'onset', 0.6),
    'gear': ('mx_gear/Soft Gear 1.wav', 'onset', 1.0),
    'glitch': ('mx_ui2/Ui Glitch, Flicker, Text  (2).wav', 'onset', 0.5),
    'riser': ('mx_riser/Smooth Riser.wav', 'end', 2.2),
    'whoosh_fall': ('mx_whoosh/Whoosh Deep Light 2.wav', 'peak', 1.0),
    'whoosh_low': ('mx_whoosh/Cinematic Low Whoosh.wav', 'peak', 1.6),
    'sub_soft': ('sfx_ui/Sub Drop 2.wav', 'onset', 2.0),
    'tick': ('mx_clicks/Click 2.wav', 'onset', 0.15),
    'swipe': ('mx_ui2/Ui stretch.wav', 'onset', 1.0),
    'thunk': ('mx_gear/Soft Gear 2.wav', 'onset', 0.8),
    'servo': ('cutflow/mixkit-user-interface-zoom-out-2620.wav', 'onset', 1.2),
    'shine': ('cutflow/Shine Sound Effect.mp3', 'onset', 2.0),
}
cache = {}
def sfx_clip(name):
    if name in cache: return cache[name]
    path, align, maxlen = MAP[name]
    a = load(f'{SFXD}/{path}', 2)
    env = np.abs(a).max(1)
    on = int(np.argmax(env > env.max() * 0.06))
    if align == 'onset': a = a[on:]; anchor = 0
    elif align == 'peak':
        k = int(0.02 * SR); r = np.convolve(env, np.ones(k) / k, 'same'); anchor = int(np.argmax(r)); a = a;
    else: anchor = len(a)  # 'end'
    L = int(maxlen * SR)
    if align != 'end' and len(a) > L:
        a = a[:L].copy(); f = int(0.08 * SR); a[-f:] *= np.linspace(1, 0, f)[:, None]
    a = a / (np.abs(a).max() + 1e-9) * 0.9   # peak-normalise every SFX, then apply cue gain
    cache[name] = (a, anchor); return cache[name]

def synth(s):
    """procedural layers: engine idle/judder rumble and analogue TV static"""
    n = int(s['dur'] * SR); tt = np.arange(n) / SR; rng = np.random.default_rng(11)
    if s['name'] == 'syn_rumble':
        f0 = 26.0  # ~780 rpm 4-cyl firing frequency
        a = sum(np.sin(2 * np.pi * f0 * h * tt + h) / h for h in range(1, 7))
        a += 0.25 * np.convolve(rng.normal(0, 1, n), np.ones(60) / 60, 'same')   # low mechanical noise
        sh, go = s['shake'], s['go']
        judder = np.clip((tt - sh) / 0.35, 0, 1) * (1 - np.clip((tt - go - 0.3) / 0.9, 0, 1))
        a *= 1 + judder * (0.9 * np.sin(2 * np.pi * 13 * tt) + 0.5)                # amplitude judder at the bite point
        env = np.clip(tt / 0.4, 0, 1) * np.clip((s['dur'] - tt) / 0.5, 0, 1)
        a = a * env
    else:  # syn_static
        a = rng.normal(0, 1, n)
        a = a - np.convolve(a, np.ones(8) / 8, 'same')                            # remove lows -> hiss
        gate = (rng.random(n // 480 + 1) > 0.35).repeat(480)[:n]                  # choppy 10 ms gating
        a = a * gate * np.clip(tt / 0.02, 0, 1) * np.clip((s['dur'] - tt) / 0.12, 0, 1)
    a = (a / (np.abs(a).max() + 1e-9) * 0.9).astype(np.float32)
    return np.stack([a, a], 1), 0

sfx = np.zeros((N, 2), np.float32)
for s in SFX:
    a, anchor = synth(s) if s['name'].startswith('syn_') else sfx_clip(s['name'])
    st = int(s['t'] * SR) - anchor
    if st < 0: a = a[-st:]; st = 0
    g = 10 ** (s['vol'] / 20)
    e = min(N, st + len(a)); sfx[st:e] += a[:e - st] * g

# ---------- music beds with voice ducking ----------
v_env = np.sqrt(np.convolve(voice ** 2, np.ones(int(0.05 * SR)) / int(0.05 * SR), 'same'))
active = (v_env > 0.02).astype(np.float32)
k = int(0.35 * SR); duck = np.convolve(active, np.ones(k) / k, 'same')  # smooth attack/release
duck_gain = 10 ** (-7 * np.clip(duck * 1.6, 0, 1) / 20)
VRMS = float(np.sqrt((voice[active > 0] ** 2).mean()))
print('voice rms dBFS', 20 * np.log10(VRMS))
music = np.zeros((N, 2), np.float32)
for m in META['music']:
    a = load(f"{MUSD}/{m['track']}.mp3", 2)
    o0 = int(m['start'] * SR); n = int((m['end'] - m['start']) * SR); off = int(m['off'] * SR)
    seg = a[off:off + n]
    if len(seg) < n:  # loop the track with 2 s equal-power crossfades
        xf = int(2 * SR); out = seg.copy()
        while len(out) < n:
            r = np.linspace(0, 1, xf)[:, None]
            out = np.concatenate([out[:-xf], out[-xf:] * np.cos(r * np.pi / 2) + a[:xf] * np.sin(r * np.pi / 2), a[xf:]])
        seg = out[:n]
    fi, fo = int(m['fi'] * SR), int(m['fo'] * SR)
    env = np.ones(n, np.float32); env[:fi] = np.linspace(0, 1, fi); env[-fo:] = np.linspace(1, 0, fo)
    seg = seg / (np.sqrt((seg ** 2).mean()) + 1e-9) * VRMS  # RMS-match the voice, then gain = dB under voice
    e = min(N, o0 + n)
    music[o0:e] += seg[:e - o0] * env[:e - o0, None] * 10 ** (m['gain'] / 20) * duck_gain[o0:e, None]

mix = voice[:, None] * 1.0 + sfx + music
mix = mix[:int(TOTAL * SR)]
np.clip(mix, -1, 1, out=mix)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-',
                '-c:a', 'pcm_f32le', OUT + '.pre.wav'], input=mix.astype(np.float32).tobytes(), check=True)
# two-pass loudnorm to -14 LUFS, TP -1
p = subprocess.run(['ffmpeg', '-hide_banner', '-i', OUT + '.pre.wav', '-af', 'loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json',
                    '-f', 'null', '-'], stderr=subprocess.PIPE, text=True).stderr
j = json.loads(p[p.rfind('{'):p.rfind('}') + 1])
af = (f"loudnorm=I=-14:TP=-1.2:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
      f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', OUT + '.pre.wav', '-af', af + ',aresample=48000', '-c:a', 'pcm_s16le', OUT], check=True)
print('mix done', j['input_i'])
