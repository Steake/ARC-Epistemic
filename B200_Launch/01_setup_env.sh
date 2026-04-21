#!/usr/bin/env bash
# ==============================================================================
# B200 72B SCALE-UP: Environment Setup
# Architecture: NVIDIA B200 (192GB VRAM) running native BF16 HuggingFace
# ==============================================================================

set -e

echo ">>> Setting up Python environment for 72B B200 scale-up..."

# 1. Ensure package lists are updated and native build tools are present
apt-get update && apt-get install -y git build-essential ninja-build python3-dev

# 2. Upgrade pip
python3 -m pip install --upgrade pip --break-system-packages

# 3. Install core PyTorch if missing, but RunPod usually has it natively.
# We ensure we have transformers, peft, trl, accelerate, deepspeed
echo ">>> Installing core HuggingFace stack..."
python3 -m pip install --break-system-packages \
    transformers==4.43.3 \
    accelerate==0.33.0 \
    peft==0.12.0 \
    trl==0.9.6 \
    bitsandbytes==0.43.1 \
    datasets \
    scipy \
    pandas \
    numpy \
    einops \
    sentencepiece

# 4. Optional: Flash Attention 2 (Try to install, but allow failure since we pivot to SDPA)
echo ">>> Attempting Flash Attention 2 for Blackwell sm_100..."
# If this fails, no problem—02_generate_72b_signals.py is now SDPA-hardened.
python3 -m pip install flash-attn --no-build-isolation --break-system-packages || echo "!!! Flash-Attn failed. Falling back to Native Torch SDPA in 02_generator_72b.py"

# 5. Node/NVM Environment (User Requirement)
export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"
nvm use 20 || echo "NVM use 20 failed, trying system node"

echo ">>> B200 Environment Setup Complete!"
echo ">>> Strategy: Native BF16 + SDPA Attention (sm_100 optimized)"
echo "You can now run 'python3 02_generate_72b_signals.py'"
