#!/bin/bash
echo "--- vulkaninfo ---"
vulkaninfo --summary 2>&1 | head -30
echo "--- df ---"
df -h /home/holetown
echo "--- dpkg clang ---"
dpkg -l clang-12 2>/dev/null | tail -3
echo "--- nvidia-smi ---"
nvidia-smi --query-gpu=driver_version,name,memory.total --format=csv,noheader 2>/dev/null || echo "nvidia-smi not available"
echo "--- cmake ---"
cmake --version 2>/dev/null | head -1
