#!/bin/bash
# Copies scratch work (transcripts, agent outputs) into the repo, commits and pushes. Safe to re-run.
D=/tmp/claude-0/-home-user-sampleapp/30798340-a375-5643-b87f-08ff7774e538/scratchpad/joseph
cd /home/user/sampleapp || exit 1
T=.claude/skills/joseph-editing-style/training
mkdir -p $T/work $T/out
[ -d $D/work ] && cp $D/work/*.words.json $D/work/*.transcript.txt $D/work/*.events.txt $T/work/ 2>/dev/null
[ -d $D/out ] && cp -r $D/out/. $T/out/ && find $T/out -type d -name tmp -prune -exec rm -rf {} +
git add -A $T .claude/skills/video-references >/dev/null 2>&1
git diff --cached --quiet && exit 0
git commit -q -m "Joseph style training: autosave progress ($(ls $T/work/*.words.json 2>/dev/null | wc -l)/18 transcripts, $(ls $T/out/*/breakdown.md 2>/dev/null | wc -l)/18 breakdowns)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01S9NCUHX1YMWTimNqVczWZA"
for i in 1 2 3 4; do git push -q -u origin ccr-35ee94d1-rb096u && break; sleep $((2**i)); done
