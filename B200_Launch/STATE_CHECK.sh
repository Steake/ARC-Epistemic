#!/usr/bin/env bash
# ==============================================================================
# B200 72B SCALE-UP: Real-time Status Monitor
# ==============================================================================

WATCH_FILE="/workspace/supervision_72B.jsonl"
LOG_FILE="/workspace/generator_72b_native.log"

watch -n 2 "
    echo '--- [72B GENERATOR STATUS] ---'
    tail -n 15 $LOG_FILE 2>/dev/null
    echo '-------------------------------'
    echo -n 'JSONL Entries: '
    wc -l $WATCH_FILE 2>/dev/null || echo '0'
    echo '-------------------------------'
    echo -n 'GPU VRAM Load: '
    nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader,nounits 2>/dev/null || echo 'GPU OFFLINE'
"
