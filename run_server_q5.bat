@echo off
title llama.cpp Server (Qwen 7B Q5_K_M)
echo =======================================================================
echo Starting llama.cpp Server using Qwen2.5-Coder-7B-Instruct (Q5_K_M)
echo Backend: Vulkan (GPU Hardware Acceleration)
echo VRAM profile: ~5.15 GB (Excellent for 8GB VRAM)
echo Context size: 16,384 tokens
echo API Endpoint: http://127.0.0.1:8080/v1
echo =======================================================================
cd /d "%~dp0"
bin\llama-server.exe -m models\qwen2.5-coder-7b-instruct-q5_k_m.gguf -ngl 99 -c 16384 -np 1 --port 8080 --host 127.0.0.1
pause
