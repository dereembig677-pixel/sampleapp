# usage: mix.py <t0> <t1> <out.wav>   voice (raw.mp4) + targeted SFX (no music), all sounds from the user's Google Drive library (drive/)
import subprocess, sys
D = 'drive/'
# measured onset/peak of each file (s) so the audible hit lands on the event time
HIT = {'tonal_whoosh.wav': .21, 'whoosh1.wav': .76, 'scifi_click2.mp3': .14, 'scifi_click4.mp3': .42, 'scifi_click5.mp3': .29,
       'scifi_click8.mp3': .35, 'text_anim.wav': .06, 'text_anim3.wav': .06, 'sharp_hit.mp3': .04, 'ui_popup.mp3': .02,
       'select2.mp3': .02, 'zoom_out.wav': .32, 'shine.mp3': .18, 'sub_drop2.wav': .05, 'achievement.wav': .02,
       'ui_sound6.mp3': .09, 'sound7.mp3': .05, 'beeps_wrong.wav': 0, 'error.wav': .11, 'riser2.wav': .92,
       'data_processing.wav': .03, 'positive_ascending.wav': .06, 'select_confirm.wav': 0, 'unlock.mp3': .08}
# (event time, file, gain dB, max duration) – targeted: one sound per real on-screen event, no music bed
S = [(0.40, 'tonal_whoosh.wav', -20, 1.4),        # hook text enters
     (1.40, 'sharp_hit.mp3', -20, .5),            # «قوانین» glow keyword lands
     (1.90, 'ui_popup.mp3', -16, .45),            # «مالیاتیه» pill pops
     (2.91, 'tonal_whoosh.wav', -22, 1.4),        # cut to beat 2
     (3.46, 'text_anim3.wav', -13, 1.2),          # «برای توئه» reveal
     (4.56, 'sub_drop2.wav', -18, 1.6),           # inverted flash
     (5.34, 'sharp_hit.mp3', -20, .5),            # «فرق» keyword
     (5.84, 'ui_popup.mp3', -16, .45),            # «هوش مصنوعی مالیاتی» pill
     (7.18, 'select2.mp3', -20, .6),              # Dehnaad card
     (8.20, 'sharp_hit.mp3', -20, .5),            # VS
     (9.22, 'sound7.mp3', -18, 1.2),              # green «؟»
     (10.12, 'whoosh1.wav', -18, 1.8),            # she shrinks into the corner
     (10.34, 'ui_popup.mp3', -18, .45),           # chat window opens
     (10.87, 'select2.mp3', -20, .6),             # question sent
     (11.54, 'ui_sound6.mp3', -20, .7)] + \
    [(12.62 + i * 0.26, ['scifi_click2.mp3', 'scifi_click5.mp3', 'scifi_click4.mp3'][i], -24, .6) for i in range(3)] + \
    [(15.32, 'beeps_wrong.wav', -22, .4),         # «منبع: ؟»
     (16.46, 'select2.mp3', -22, .6), (16.86, 'select2.mp3', -22, .6),   # «درسته؟» / «غلطه؟»
     (18.00, 'error.wav', -18, 1.6),              # «مشخص نیست»
     (19.30, 'riser2.wav', -18, 1.6), (19.28, 'sub_drop2.wav', -14, 2.4),  # Dehnaad turn (flash)
     (21.00, 'shine.mp3', -18, 1.6),              # «دهناد اپ» title
     (22.15, 'data_processing.wav', 2, 1.2),      # link lines connect
     (22.90, 'ui_sound6.mp3', -18, .7), (23.42, 'ui_sound6.mp3', -18, .7),  # law / circular cards
     (24.62, 'positive_ascending.wav', -16, 1.8), # green checks, «متصل»
     (26.45, 'text_anim3.wav', -16, 1.0),         # typing the search
     (27.20, 'select_confirm.wav', -16, .7),      # search pressed
     (27.77, 'achievement.wav', -18, 1.4),        # original law text comes back
     (29.50, 'tonal_whoosh.wav', -18, 1.4),       # she grows back to full frame
     (30.36, 'text_anim.wav', -12, 1.2), (31.10, 'text_anim.wav', -12, 1.2),  # crossed-out words enter
     (30.62, 'scifi_click4.mp3', -20, .6), (31.40, 'scifi_click4.mp3', -20, .6),  # red X drawn
     (30.92, 'sharp_hit.mp3', -16, .5), (31.70, 'sharp_hit.mp3', -16, .5),  # word breaks
     (32.33, 'whoosh1.wav', -16, 1.8),            # light-leak transition
     (33.02, 'sharp_hit.mp3', -20, .5),           # «یه ماه» keyword
     (33.36, 'ui_popup.mp3', -16, .45),           # «رایگانه» pill
     (34.58, 'ui_sound6.mp3', -18, .7),           # swaps to «پولی میشه»
     (37.12, 'ui_popup.mp3', -16, .45),           # comment box
     (37.62, 'scifi_click5.mp3', -22, .8),        # typing «اپ»
     (38.52, 'select_confirm.wav', -16, .7),      # send
     (38.64, 'positive_ascending.wav', -16, 1.8)] # comment posted
T0, T1, OUT = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
DUR = T1 - T0
cues = [(t - HIT[f], f, g, d) for t, f, g, d in S if T0 - 0.5 <= t < T1]
args = ['ffmpeg', '-v', 'error', '-y', '-ss', str(T0), '-t', str(DUR), '-i', 'raw.mp4']
fc, mix = [], []
for k, (t, f, g, d) in enumerate(cues):
    args += ['-i', D + f]; i = k + 1; trim = max(0, T0 - t); ms = max(0, int((t - T0) * 1000))
    fc.append(f'[{i}:a]atrim={trim}:{d},asetpts=N/SR/TB,aformat=sample_rates=48000:channel_layouts=stereo,afade=t=out:st={max(0, d - trim - 0.08)}:d=0.08,volume={g}dB,adelay={ms}|{ms}[s{k}]')
    mix.append(f'[s{k}]')
fc.append(f'[0:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=80,lowpass=f=14000,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=150:makeup=2,apad=whole_dur={DUR}[voice]')
fc.append('[voice]' + ''.join(mix) + f'amix=inputs={len(cues) + 1}:normalize=0,atrim=0:{DUR}[m]')
fc.append('[m]loudnorm=I=-14:TP=-1.5:LRA=9[out]')
args += ['-filter_complex', ';'.join(fc), '-map', '[out]', '-ar', '48000', '-c:a', 'pcm_s16le', OUT]
subprocess.run(args, check=True); print('cues', len(cues))
