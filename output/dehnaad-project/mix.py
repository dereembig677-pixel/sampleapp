# usage: mix.py <t0> <t1> <out.wav>   voice (raw.mp4) + music bed + SFX, all sounds from the user's Google Drive library (drive/)
import subprocess, sys
D = 'drive/'
MUSIC, MUS_OFF = D + 'music_magnetize.wav', 5.25        # track drop at 24.55 s -> lands on 19.30 s in the video
# measured onset/peak of each file (s) so the audible hit lands on the event time
HIT = {'tonal_whoosh.wav': .21, 'whoosh1.wav': .76, 'scifi_click2.mp3': .14, 'scifi_click4.mp3': .42, 'scifi_click5.mp3': .29,
       'scifi_click8.mp3': .35, 'text_anim.wav': .06, 'text_anim3.wav': .06, 'sharp_hit.mp3': .04, 'ui_popup.mp3': .02,
       'select2.mp3': .02, 'zoom_out.wav': .32, 'shine.mp3': .18, 'sub_drop2.wav': .05, 'achievement.wav': .02,
       'ui_sound6.mp3': .09, 'sound7.mp3': .05, 'beeps_wrong.wav': 0, 'error.wav': .11, 'riser2.wav': .92,
       'data_processing.wav': .03, 'positive_ascending.wav': .06, 'select_confirm.wav': 0, 'unlock.mp3': .08}
# (event time, file, gain dB, max duration)
S = [(0.05, 'sub_drop2.wav', -22, 1.6), (0.40, 'tonal_whoosh.wav', -20, 1.4), (0.44, 'scifi_click2.mp3', -24, .6),
     (1.36, 'text_anim.wav', -12, 1.2), (1.40, 'sharp_hit.mp3', -22, .5), (1.90, 'ui_popup.mp3', -16, .45), (2.12, 'select2.mp3', -22, .6),
     (2.77, 'zoom_out.wav', -22, 1.0), (2.91, 'tonal_whoosh.wav', -22, 1.4), (3.07, 'scifi_click5.mp3', -26, .8),
     (3.46, 'text_anim3.wav', -13, 1.2), (3.88, 'shine.mp3', -20, 1.6), (4.56, 'sharp_hit.mp3', -18, .5), (4.60, 'sub_drop2.wav', -24, 1.6),
     (5.04, 'scifi_click8.mp3', -26, .8), (5.34, 'text_anim.wav', -12, 1.2), (5.84, 'ui_popup.mp3', -16, .45), (6.06, 'select2.mp3', -22, .6),
     (7.02, 'zoom_out.wav', -24, 1.0), (7.10, 'tonal_whoosh.wav', -22, 1.4), (7.18, 'achievement.wav', -20, 1.4),
     (8.02, 'ui_sound6.mp3', -18, .7), (8.20, 'sharp_hit.mp3', -20, .5), (9.22, 'sound7.mp3', -18, 1.2),
     (10.05, 'whoosh1.wav', -16, 1.8), (10.08, 'ui_popup.mp3', -18, .45), (10.87, 'select2.mp3', -22, .6), (11.54, 'ui_sound6.mp3', -20, .7)] + \
    [(12.62 + i * 0.13, ['scifi_click2.mp3', 'scifi_click4.mp3', 'scifi_click5.mp3'][i % 3], -24, .6) for i in range(6)] + \
    [(15.32, 'beeps_wrong.wav', -22, .4), (16.46, 'select2.mp3', -22, .6), (16.86, 'select2.mp3', -22, .6), (18.00, 'error.wav', -18, 1.6),
     (19.30, 'riser2.wav', -18, 1.6), (19.28, 'sub_drop2.wav', -14, 2.4), (19.34, 'ui_popup.mp3', -16, .45), (21.00, 'shine.mp3', -18, 1.6),
     (22.15, 'data_processing.wav', 6, 3.3), (22.90, 'ui_sound6.mp3', -18, .7), (23.42, 'ui_sound6.mp3', -18, .7),
     (24.62, 'positive_ascending.wav', -16, 1.8), (25.07, 'ui_popup.mp3', -18, .45), (26.45, 'text_anim3.wav', -16, 1.0),
     (27.20, 'select_confirm.wav', -16, .7), (27.77, 'achievement.wav', -18, 1.4), (28.56, 'shine.mp3', -22, 1.6),
     (29.62, 'tonal_whoosh.wav', -18, 1.4), (30.36, 'text_anim.wav', -12, 1.2), (30.62, 'sharp_hit.mp3', -18, .5),
     (31.10, 'text_anim.wav', -12, 1.2), (31.40, 'sharp_hit.mp3', -18, .5), (32.33, 'whoosh1.wav', -16, 1.8),
     (32.53, 'scifi_click8.mp3', -26, .8), (33.02, 'text_anim.wav', -12, 1.2), (33.36, 'ui_popup.mp3', -16, .45), (33.58, 'select2.mp3', -22, .6),
     (34.58, 'ui_sound6.mp3', -18, .7), (35.00, 'zoom_out.wav', -24, 1.0), (35.68, 'scifi_click2.mp3', -26, .6),
     (37.12, 'ui_popup.mp3', -16, .45), (37.62, 'scifi_click5.mp3', -22, .8), (37.62, 'text_anim.wav', -12, 1.2),
     (38.52, 'select_confirm.wav', -16, .7), (38.64, 'positive_ascending.wav', -16, 1.8), (38.87, 'select2.mp3', -20, .6)]
T0, T1, OUT = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
DUR = T1 - T0
cues = [(t - HIT[f], f, g, d) for t, f, g, d in S if T0 - 0.5 <= t < T1]
args = ['ffmpeg', '-v', 'error', '-y', '-ss', str(T0), '-t', str(DUR), '-i', 'raw.mp4', '-ss', str(MUS_OFF + T0), '-i', MUSIC]
fc, mix = [], []
for k, (t, f, g, d) in enumerate(cues):
    args += ['-i', D + f]; i = k + 2; trim = max(0, T0 - t); ms = max(0, int((t - T0) * 1000))
    fc.append(f'[{i}:a]atrim={trim}:{d},asetpts=N/SR/TB,aformat=sample_rates=48000:channel_layouts=stereo,afade=t=out:st={max(0, d - trim - 0.08)}:d=0.08,volume={g}dB,adelay={ms}|{ms}[s{k}]')
    mix.append(f'[s{k}]')
fc.append(f'[0:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=80,lowpass=f=14000,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=150:makeup=2,apad=whole_dur={DUR},asplit=2[voice][sc]')
fade_out = f',afade=t=out:st={max(0, 39.05 - T0)}:d=0.48' if T1 > 39 else ''
fc.append(f'[1:a]atrim=0:{DUR},asetpts=N/SR/TB,aformat=sample_rates=48000:channel_layouts=stereo,volume=-19dB,afade=t=in:d=0.25{fade_out}[mus]')
fc.append('[mus][sc]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=300[duck]')
fc.append('[voice][duck]' + ''.join(mix) + f'amix=inputs={len(cues) + 2}:normalize=0,atrim=0:{DUR}[m]')
fc.append('[m]loudnorm=I=-14:TP=-1.5:LRA=9[out]')
args += ['-filter_complex', ';'.join(fc), '-map', '[out]', '-ar', '48000', '-c:a', 'pcm_s16le', OUT]
subprocess.run(args, check=True); print('cues', len(cues))
