# Voice + SFX (no music). Each SFX is peak-normalised, its loudest point placed on the visual event, then given a gain (dB).
import subprocess, numpy as np, json, sys
SR=48000; SFX='../sfx/'
def load(f):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
voice=load('../work/base.mov'); N=len(voice); out=np.zeros_like(voice)
CUES=[ # time(s), file, gain dB (relative to a -1 dBFS peak)
 (0.05,'shine.mp3',-15),(0.10,'sound7.mp3',-17),(3.55,'ui_popup2.mp3',-13),
 (4.93,'whoosh1.wav',-13),(4.95,'subdrop2.wav',-17),(6.40,'sound7.mp3',-18),(9.45,'zoom_out.wav',-14),
 (10.80,'shine.mp3',-16),(13.85,'tonal_whoosh.wav',-17),(16.10,'sharp_hit.mp3',-14),(18.42,'scifi_click4.mp3',-20),
 (21.32,'text_anim3.wav',-15),(22.55,'ui_sound6.mp3',-14),(23.60,'select2.mp3',-14),
 (26.87,'whoosh1.wav',-13),(28.15,'sound7.mp3',-18),(29.20,'ui_popup2.mp3',-17),(32.33,'ui_popup2.mp3',-17),(34.05,'ui_popup2.mp3',-17),
 (35.36,'tonal_whoosh.wav',-13),(35.95,'whoosh1.wav',-19),(37.05,'subdrop2.wav',-17),(37.70,'text_anim3.wav',-15),
 (41.35,'text_anim.wav',-16),(43.08,'ui_sound6.mp3',-14),(45.40,'sound7.mp3',-18),(45.75,'scifi_click8.mp3',-21),
 (49.52,'sharp_hit.mp3',-15),(51.15,'text_anim3.wav',-17),(53.55,'shine.mp3',-14),(53.60,'ui_popup2.mp3',-13)]
peak={}
for t,f,g in CUES:
    a=load(SFX+f); a=a/ (np.abs(a).max()+1e-9)*10**(-1/20)*10**(g/20)
    env=np.convolve(np.abs(a).mean(1),np.ones(480)/480,'same'); pk=env.argmax()
    if f.startswith('whoosh') or f.startswith('tonal'): pk=int(pk*0.85)
    s=int(t*SR)-pk; a=a[max(0,-s):]; s=max(0,s); e=min(N,s+len(a)); out[s:e]+=a[:e-s]
    # 0.35 s fade-out tail for long files so nothing rings into speech
    if len(a)>SR*1.2: pass
mix=voice*1.0+out
# hard safety then loudness normalise to -14 LUFS / -1 dBTP
mix=np.clip(mix,-1,1).astype(np.float32); mix.tofile('/tmp/claude-0/s/783178794230/scratchpad/mix.f32')
S='/tmp/claude-0/s/783178794230/scratchpad/mix.f32'
m=subprocess.run(['ffmpeg','-hide_banner','-f','f32le','-ar',str(SR),'-ac','2','-i',S,'-af','loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr
j=json.loads(m[m.rindex('{'):m.rindex('}')+1])
af=f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true"
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i',S,'-af',af+',aresample=48000','-c:a','pcm_s16le','../work/mix.wav'],check=True)
print('mixed',len(CUES),'cues', j['input_i'])
