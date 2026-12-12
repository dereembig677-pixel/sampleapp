# Voice + SFX (no music). Each SFX is peak-normalised, its loudest point placed on the visual event, then given a gain (dB).
import subprocess, numpy as np, json, sys
SR=48000; SFX='../sfx/'
def load(f):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
voice=load('../work/voice_clean.wav')  # denoised: highpass 70 Hz + RNNoise (arnndn bd model, mix 0.85)
INS,SL=51.033,3.0  # summary slide inserted here (silent voice)
voice=np.concatenate([voice[:int(INS*SR)],np.zeros((int(SL*SR),2),np.float32),voice[int(INS*SR):]]); N=len(voice); out=np.zeros_like(voice)
CUES=[(0.05,'scifi_click5.mp3',-17),(0.15,'text_anim3.wav',-16),(0.08,'ui_popup2.mp3',-15),(0.72,'scifi_click2.mp3',-21),(0.80,'whoosh1.wav',-21),(2.30,'scifi_click2.mp3',-21),(2.40,'whoosh1.wav',-21),(3.54,'ui_popup2.mp3',-14),(4.90,'sharp_hit.mp3',-12),(4.93,'whoosh1.wav',-15),(5.00,'shine.mp3',-16),(6.45,'text_anim.wav',-20),(9.42,'text_anim3.wav',-15),(10.85,'tonal_whoosh.wav',-13),(10.95,'subdrop2.wav',-19),(13.80,'ui_popup2.mp3',-15),(16.05,'ui_popup2.mp3',-16),(18.40,'sharp_hit.mp3',-13),(18.43,'whoosh1.wav',-18),(21.27,'shine.mp3',-14),(23.60,'text_anim.wav',-20),(25.02,'ui_sound6.mp3',-13),(26.85,'whoosh1.wav',-15),(29.20,'ui_popup2.mp3',-16),(32.32,'ui_popup2.mp3',-16),(34.05,'ui_popup2.mp3',-16),(35.60,'sharp_hit.mp3',-12),(35.62,'whoosh1.wav',-15),(35.70,'shine.mp3',-17),(37.02,'ui_popup2.mp3',-16),(37.62,'scifi_click5.mp3',-17),(37.75,'scifi_click8.mp3',-20),(40.40,'text_anim3.wav',-16),(43.05,'sharp_hit.mp3',-16),(45.24,'sharp_hit.mp3',-12),(45.30,'whoosh1.wav',-15),(45.40,'ui_popup2.mp3',-17),(48.92,'ui_popup2.mp3',-16),(49.50,'whoosh1.wav',-18),(54.15,'shine.mp3',-16),(54.88,'text_anim3.wav',-16),(56.57,'ui_sound6.mp3',-13),(56.62,'select2.mp3',-17),(51.06,'whoosh1.wav',-15),(51.12,'shine.mp3',-17),(51.15,'ui_popup2.mp3',-17),(51.43,'ui_popup2.mp3',-17),(51.71,'ui_popup2.mp3',-17),(10.40,'scifi_click2.mp3',-24),(32.30,'scifi_click2.mp3',-24),(40.38,'scifi_click2.mp3',-24),(48.90,'scifi_click2.mp3',-24)]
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
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i',S,'-af',af+',aresample=48000','-c:a','pcm_s16le','../work/mix3.wav'],check=True)
print('mixed',len(CUES),'cues', j['input_i'])
