#!/usr/bin/env bash
# uso: bash tools/run_chapter.sh 03
CH="$1"
cfg() { python3 -c "import json;print(json.load(open('triggers/render.json')).get('$1','$2'))"; }
export NORAK_W=$(cfg w 1920) NORAK_H=$(cfg h 1080) NORAK_FPS=$(cfg fps 30) NORAK_CACHE=cache/tts PYTHONUNBUFFERED=1
export NORAK_VOICE=$(cfg voice pt-BR-AntonioNeural) NORAK_RATE=$(cfg rate +0%) NORAK_PITCH=$(cfg pitch -2Hz)
PREVIEW=$(cfg preview 0)
mkdir -p logs out
LOG="logs/render_${CH}.txt"
echo "START $(date -u +%T) cap=$CH ${NORAK_W}x${NORAK_H}@${NORAK_FPS} preview=$PREVIEW voz=$NORAK_VOICE" | tee "$LOG"
if [ "$PREVIEW" != "0" ]; then
  python -m norak.build "$CH" --preview "$PREVIEW" 2>&1 | tee -a "$LOG"
else
  python -m norak.build "$CH" 2>&1 | tee -a "$LOG"
fi
rc=${PIPESTATUS[0]}
echo "EXIT $rc $(date -u +%T)" | tee -a "$LOG"
ls -la out/*.mp4 2>&1 | tee -a "$LOG"
exit $rc
