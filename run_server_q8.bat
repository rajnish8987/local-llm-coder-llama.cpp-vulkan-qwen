@echo off
title llama.cpp Server (Qwen 7B Q8_0)
echo =======================================================================
echo Starting llama.cpp Server using Qwen2.5-Coder-7B-Instruct (Q8_0)
echo Backend: Vulkan (GPU Hardware Acceleration)
echo VRAM profile: ~7.7 GB (Caution: Tight fit on 8GB VRAM)
echo Context size: 8192 tokens (Restricted to prevent GPU VRAM overflow)
echo API Endpoint: http://127.0.0.1:8080/v1
echo =======================================================================
cd /d "%~dp0"
bin\llama-server.exe -m models\qwen2.5-coder-7b-instruct-q8_0.gguf -ngl 99 -c 8192 -np 1 --port 8080 --host 127.0.0.1
pause
