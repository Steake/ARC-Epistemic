#!/bin/bash
# setup_h200.sh — Remote H200 NVL environment setup for ARC-Epistemic.
set -e

echo "[1/3] Updating system and installing dependencies..."
# Unminimize if needed for full interactive shell features
if [ -f /etc/debian_version ] && [ ! -f /usr/bin/man ]; then
    echo "Running unminimize..."
    yes | unminimize
fi
apt-get update && apt-get install -y tmux
pip install --upgrade pip
pip install transformers datasets peft accelerate bitsandbytes tqdm tensorboard

echo "[2/3] Preparing directory structure..."
mkdir -p checkpoints/control
mkdir -p checkpoints/epistemic
mkdir -p results

echo "[3/3] Verifying GPU access (NVLink / H100/H200)..."
python3 -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}'); print(f'GPU count: {torch.cuda.device_count()}'); print(f'GPU 0: {torch.cuda.get_device_name(0)}')"

echo ""
echo "==== Setup Complete ===="
echo "You can now start training with:"
echo "  python Kaggle_Submission_Final/scripts/train_on_h200.py --mode both"
echo "========================="
