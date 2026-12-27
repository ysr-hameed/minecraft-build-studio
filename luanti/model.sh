#!/usr/bin/env bash
set -euo pipefail
export NODE_LLAMA_CPP_SKIP_DOWNLOAD=true
npm install --ignore-scripts --no-save --no-audit --no-fund --loglevel=error node-llama-cpp@3.22.1
url='https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/dd26da440ef0330c47919d1ecae0966d24022222/qwen2.5-1.5b-instruct-q4_k_m.gguf'
curl -fsSL --retry 2 --max-time 130 "$url" -o planner.gguf
echo '6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e  planner.gguf' | sha256sum -c -
cp "$(dirname "$0")/concept.mjs" ./
node concept.mjs
