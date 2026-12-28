"""Adds one marked line to edit-video. Safe to run again; --remove takes it out."""
import re, sys
from pathlib import Path
p = Path.home() / '.claude/skills/edit-video/SKILL.md'
A, Z = '<!-- client-reference:start -->', '<!-- client-reference:end -->'
B = f"""

{A}
## 1c. Clinic and medical Reels: `client-reference-style`
For clinic or doctor Reels, or «ادیت دکتر», load `client-reference-style` and use only that style (after the question at the top).
The hard rules of this file still win.
{Z}
"""
s = p.read_text(encoding='utf-8')
n = re.sub(r'\n*' + re.escape(A) + '.*?' + re.escape(Z) + r'\n', '\n', s, flags=re.S)
if '--remove' not in sys.argv:
    i = n.find('\n## 2. Workflow')
    n = n.rstrip('\n') + B if i < 0 else n[:i].rstrip('\n') + B + n[i:]
if n != s:
    p.write_text(n, encoding='utf-8')
