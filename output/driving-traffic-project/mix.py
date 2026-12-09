"""Audio mix: cleaned voice following the EDL + SFX + music beds (ducked) -> loudness-normalised master.
usage: python mix.py <raw.mp4> <sfxdir> <musicdir> <out.wav>
"""
import sys, json, subprocess, numpy as np

RAW, SFXD, MUSD, OUT = sys.argv[1:5]
SR = 48000
EDL = json.load(open('edl.json')); META = json.load(open('meta.json')); SFX = json.load(open('sfx.json'))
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
MAP = {
    'whoosh_up': ('mx_whoosh/High And Fast Whoosh.wav', 'peak', 1.2),
    'whoosh_down': ('mx_whoosh/Whoosh Deep Short.wav', 'peak', 1.0),
    'hit': ('sfx_ui/artificial-experimental-sharp-hit-412512.mp3', 'onset', 0.6),
    'glitch': ('mx_ui2/Ui Glitch, Flicker, Text  (2).wav', 'onset', 0.6),
    'error': ('cutflow/CB Sounddesign - Activation - Descending Beeps Wrong.wav', 'onset', 0.5),
    'pop': ('sfx_ui/ui-pop-up-2-197887.mp3', 'onset', 0.5),
    'whoosh_cine': ('mx_whoosh/Cinematic Fast Whoosh.wav', 'peak', 1.4),
    'whoosh_fast': ('mx_whoosh/Fast Whoosh.wav', 'peak', 1.0),
    'riser': ('mx_riser/Premium Riser.wav', 'end', 2.5),
    'subdrop': ('sfx_ui/Sub Drop 2.wav', 'onset', 3.0),
    'click_sci': ('sfx_ui/AM - SCI FI CLICK 5.MP3', 'onset', 0.8),
    'ui_open': ('mx_ui2/Ui Open.wav', 'onset', 0.8),
    'pop_soft': ('mx_pop/Smooth Pop.wav', 'onset', 0.5),
    'whoosh_data': ('mx_whoosh/Data_Whoosh.wav', 'peak', 1.6),
    'ui_premium': ('mx_ui2/UI Premium Open.wav', 'onset', 1.6),
    'gear': ('mx_gear/Smooth And Premium Gear.wav', 'onset', 1.3),
    'hit_soft': ('sfx_ui/Text Animation 3.wav', 'onset', 1.0),
    'click_digital': ('mx_ui2/Ui Click Digital 03.wav', 'onset', 0.3),
    'pop_item': ('mx_pop/Normal Pop.wav', 'onset', 0.6),
    'success': ('cutflow/Ni Sound - Matching Game - Positive Notification Ascending Synth.wav', 'onset', 1.8),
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

sfx = np.zeros((N, 2), np.float32)
for s in SFX:
    a, anchor = sfx_clip(s['name'])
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
    if len(seg) < n: seg = np.concatenate([seg, a[:n - len(seg)]])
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
