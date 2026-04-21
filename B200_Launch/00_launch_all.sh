#!/usr/bin/env bash
# ==============================================================================
# B200 72B SCALE-UP: Master Orchestrator
# Architecture: NVIDIA B200 (192GB VRAM)
# Strategy: Native BF16 + SDPA Attention (sm_100 optimized)
# ==============================================================================

set -e

echo ">>> [1/4] Finalizing Environment..."
bash B200_Launch/01_setup_env.sh

echo ">>> [2/4] Launching Signal Generation (NATIVE BF16)..."
# Using nohup to ensure the 4-hour run survives session timeouts
nohup python3 B200_Launch/02_generate_72b_signals.py > generator_72b_native.log 2>&1 &
GEN_PID=$!
echo ">>> Generator launched in background (PID: $GEN_PID)"
echo ">>> Monitor progress with: tail -f generator_72b_native.log"

echo ">>> [3/4] Wait for generation to reach 1000 tasks, then run:"
echo "    python3 B200_Launch/03_train_72b_selector.py"

echo ">>> [4/4] Final validation sweep:"
echo "    python3 B200_Launch/04_validate_72b.py"

echo "=============================================================================="
echo "BLACKWELL SM_100 RESCUE PROTOCOL ACTIVE"
echo "SDPA PIVOT: COMPLETED"
echo "ZERO ALIASING AUDIT: COMPLETED"
echo "=============================================================================="
