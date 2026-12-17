#!/bin/bash
# Loudness check for exported reels: integrated LUFS, true peak, and a per-second curve.
# Usage: loudness_report.sh file.mp4 [--curve]
f="$1"
ffmpeg -nostats -i "$f" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I:|Peak:)" | tr -s ' '
if [ "$2" = "--curve" ]; then
  ffmpeg -nostats -i "$f" -af "ebur128=metadata=1,ametadata=print:key=lavfi.r128.M:file=-" -f null - 2>/dev/null \
  | awk -F'[ =:]+' '/pts_time/{t=$NF} /lavfi.r128.M/{m=$NF; b=int(t); s[b]+=m; c[b]++} END{for(i=0;i<600;i++) if(c[i]) printf "%3ds %6.1f\n", i, s[i]/c[i]}' | paste - - - - - -
fi
