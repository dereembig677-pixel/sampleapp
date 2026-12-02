# MediaKey hiring - v2 element plan (every object, entry to exit)

User notes for v2: words appear only when spoken, with Gaussian blur that clears as the word is said;
no text on the speaker's face; built to hold viewers to the end; no separate full-screen page - the wall
behind the speaker splits and slides down to reveal the blue background with the text.

| Element | Entry | Exit |
|---|---|---|
| Caption words | at word start (Whisper, checked against audio level), 3 f fade + 16 px blur clearing over the word (6-10 f) | block: 4 f blur + fade + 14 px up |
| NOW HIRING badge (top, y 300) | 0.2 s, 10 f blur-in | 7.2 s, 8 f fade (hiring card takes over) |
| Growth chart card | 3.72 s, grows from hands 14 f, bars stagger 3 f, counter 30 f | 5.30 s, 8 f slide down + blur fade |
| Hiring card | 7.38 s, grows from hands, lines write on 6 f apart | 10.20 s, 8 f slide down + fade |
| Wall split | 10.40 s left half drops (10 f in-out), right half +2 f; blue layer behind, speaker kept via matte | 12.12 s / 12.18 s halves rise back (10 f) |
| "the best / of the best." (blue layer, above head) | word by word, blur clears per word | 12.24 s, 5 f blur fade |
| Camera | 1.15->1 settle in 6 f; slow push-in; closer jump cut 6.32 s; push 1.23->1.40 during split | eases back out 12.10-12.45 s, then to wide by 13 s |
| Salary card (blurred amount, lock) | 14.34 s, grows from hands | held to last frame (cliffhanger) |

QC: face detected in all 466 frames, 0 frames with text on the face, closest caption 48 px below the chin;
all text inside the Shorts safe zone; -13.9 LUFS, peak -3.3 dB.
