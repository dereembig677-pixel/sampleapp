#!/bin/bash
# seg.sh i0 i1 : overlay frames -> composite -> chunk, then remove that chunk's overlay PNGs
cd /tmp/claude-0/s/548603896006/scratchpad/job3
o=/tmp/claude-0/s/548603896006/scratchpad/job3/seg4/c_$(printf %05d $1).mp4
[ -s $o ] && exit 0
node ov2.js 60 $1 $2 /tmp/claude-0/s/548603896006/scratchpad/job3/seg4/ov_$1 && python3 comp3.py render $1 $2 $o.tmp.mp4 /tmp/claude-0/s/548603896006/scratchpad/job3/seg4/ov_$1 && mv $o.tmp.mp4 $o && find /tmp/claude-0/s/548603896006/scratchpad/job3/seg4/ov_$1 -name '*.png' -delete && rmdir /tmp/claude-0/s/548603896006/scratchpad/job3/seg4/ov_$1
