#!/usr/bin/env python3
"""Connects the 8 Joseph-course skills to the user's edit-video skill. Safe to run many times; changes nothing else.
integrate.py [skills_dir]      adds the routing block and the index
integrate.py --remove          takes both out again"""
import pathlib, sys
A = [a for a in sys.argv[1:] if not a.startswith('--')]; K = pathlib.Path(A[0]) if A else pathlib.Path.home() / '.claude/skills'
here = pathlib.Path(__file__).resolve().parent; f = K / 'edit-video/SKILL.md'; b, e = '<!-- joseph-8:start -->', '<!-- joseph-8:end -->'
if not f.exists(): sys.exit('edit-video not found: skills still work on their own')
s = f.read_text(encoding='utf-8')
if b in s: s = s[:s.index(b)].rstrip('\n') + '\n\n' + s[s.index(e) + len(e):].lstrip('\n')
idx = f.parent / 'joseph-8-index.md'
if '--remove' in sys.argv: f.write_text(s, encoding='utf-8'); idx.unlink(missing_ok=True); print('removed'); sys.exit()
block = b + '\n' + (here / 'routing.md').read_text(encoding='utf-8').strip() + '\n' + e + '\n\n'; mark = '## 2. Workflow'
s = s.replace(mark, block + mark, 1) if mark in s else s.rstrip() + '\n\n' + block
f.write_text(s, encoding='utf-8'); idx.write_text((here / 'INDEX.md').read_text(encoding='utf-8'), encoding='utf-8'); print('edit-video routing: ok')
