# Local LLM Evaluation Report: Qwen 2.5 Coder with Vulkan

This repository houses a local, GPU-accelerated inference environment for complex Data Engineering work. It is optimized to run **Qwen2.5-Coder-7B-Instruct** using **llama.cpp** with the cross-platform **Vulkan** API, running on local hardware (e.g., 8GB VRAM / 16GB System RAM).

---

## 🚀 The Core Technologies: Why llama.cpp + Vulkan?

### 1. llama.cpp (The Engine)
Historically, running large models required heavyweight frameworks like PyTorch and huge amounts of GPU VRAM. **llama.cpp** is a lightweight, dependency-free C/C++ implementation of the LLaMA/Qwen transformer architectures.
*   **Minimal Overhead:** Direct system level optimization with close-to-zero memory waste.
*   **Quantization Support:** Uses integer quantization (e.g., 5-bit, 8-bit) to reduce model weights from 16-bit floats, allowing massive models to fit onto consumer devices.
*   **OpenAI-Compatible Server:** Exposes a high-performance local web server replicating the OpenAI chat completion API structure, making it plug-and-play with developer tools.

#### ⚔️ How it compares to alternatives (Ollama & LM Studio)
*   **Ollama:** Ollama is a user-friendly wrapper built *around* llama.cpp that manages models as local daemons. While Ollama is excellent for simple CLI workflows, it abstracts away critical parameters (like fine-grained GPU layer offloading and custom context limits) and runs a persistent background service that can consume system RAM.
*   **LM Studio:** A highly polished desktop application with a visual model playground. Under the hood, it also uses llama.cpp. However, it runs a heavy Electron-based GUI that consumes additional CPU, RAM, and VRAM resources—making it less ideal for developers who want a lightweight background API server.
*   **🏆 Which is better?** **llama.cpp (Standalone)** is the best choice for this environment. It is the core engine behind both Ollama and LM Studio. Running it directly gives you raw configuration control (allowing us to tune parameters for your specific 8GB VRAM limit), features zero GUI overhead, and guarantees the highest possible inference speeds.

### 2. Vulkan (The Accelerator)
While NVIDIA's CUDA is the industry standard for AI, it locked out AMD, Intel, and integrated GPU architectures. **Vulkan** is an open-standard, low-overhead graphics and compute API.
*   **Hardware Agnostic:** Translates LLM tensor math into shader pipelines executable on Intel Arc, AMD Radeon, NVIDIA Geforce, and integrated graphics chips.
*   **Zero-Copy Memory:** Leverages Unified Memory Architectures (UMA) and unified GPU drivers to offload execution layers directly into your GPU VRAM, bypassing sluggish system CPU paths.

#### ⚔️ How it compares to alternatives (CUDA, ROCm, DirectML, Transformers)
*   **CUDA (NVIDIA):** CUDA is the gold standard for speed and software integration, but it is **hard-locked to NVIDIA hardware**. Since your system features an Intel Arc GPU, CUDA cannot be run.
*   **ROCm (AMD):** AMD's hardware acceleration backend. Like CUDA, it is vendor-locked and is primarily developed for Linux, making Windows support limited.
*   **DirectML (Microsoft):** DirectML supports cross-vendor GPUs on Windows. However, DirectML acts as a translation layer over DirectX 12, introducing computational latency and resulting in lower performance compared to native Vulkan.
*   **Transformers (PyTorch/Python):** The standard framework for AI research. PyTorch Transformers require full Python runtimes, load massive library dependencies, and struggle to perform real-time quantized inference efficiently on consumer systems.
*   **🏆 Which is better?** **Vulkan** is the absolute best backend for cross-vendor setups (AMD and Intel, such as your Intel Arc GPU). It provides direct hardware-level acceleration, bypasses the Windows translation overhead found in DirectML, and runs natively on C++ without Python-related latency.

---

## 🧠 Model Breakdown: Qwen2.5-Coder-7B-Instruct

**Qwen2.5-Coder-7B-Instruct** is Qwen's state-of-the-art coding and reasoning LLM. In benchmarks, it rivals and sometimes surpasses larger proprietary models (like GPT-4o) on programming, SQL parsing, and architectural reasoning tasks, making it ideal for **Data Engineering** design and ETL scripting.

We have downloaded and configured **two different quantization levels**:

### 📊 Quantization Performance Comparison

| Feature | Qwen2.5-Coder-7B (Q5_K_M) | Qwen2.5-Coder-7B (Q8_0) |
| :--- | :--- | :--- |
| **Model Size** | **5.07 GB** | **7.54 GB** |
| **Quantization Quality** | 5-bit (Medium) - Near lossless (~99% of F16) | 8-bit - Lossless (~99.9% of F16) |
| **VRAM Footprint** | ~5.15 GB (With Context Cache) | ~7.7 GB (With Context Cache) |
| **8GB VRAM Margin** | **~2.85 GB Free** (Safe Overhead margin) | **~0.3 GB Free** (Spillover risk) |
| **Recommended Context**| **16,384 tokens** | **8,192 tokens** |
| **Speed (Tokens/sec)** | **Fast / Fluid** (Runs 100% on GPU) | **Stalls / Thrashing** (Spills to CPU RAM) |
| **Best Use Case** | Long context scripts, ETL pipeline design, interactive debugging | High-precision single code snippet reviews |

---

## ⚡ The VRAM Performance Threshold (Crucial for 8GB VRAM)

When running local models, speed is determined by **where the model resides in memory**:
1.  **Inside VRAM (Fast):** GPU memory operates at high bandwidths (hundreds of GB/s). When the model fits inside VRAM, text generation runs at **30–60 tokens/second**.
2.  **System RAM Spillover (Slow):** If the combined size of the model + the KV cache context window exceeds your 8GB VRAM limit, llama.cpp falls back to system RAM (DDR4/DDR5) via Vulkan. System memory is significantly slower (30–60 GB/s), causing output speeds to drop to **2–6 tokens/second**.

> [!TIP]
> **Use the Q5_K_M batch launcher for daily Data Engineering work.** It leaves enough VRAM cushion to handle larger code snippets (16k context) without triggering slow system RAM fallbacks.

---

## ⚙️ Quick Start Setup

To get this environment running on your machine, follow these steps:

1. **Clone the Repository**
   ```bash
   git clone https://github.com/rajnish8987/local-llm-coder-llama.cpp-vulkan-qwen.git
   cd local-llm-coder-llama.cpp-vulkan-qwen
   ```

2. **Run the Automated Setup**
   Ensure you have Python installed, then run the setup script. It will automatically download the `llama.cpp` Vulkan binaries and the quantized Qwen models.
   ```bash
   python setup_vulkan_llama.py
   ```
   *(Note: The script supports resuming. If your connection drops, simply run it again.)*

### Directory Structure
```text
my-local-llm/
├── bin/                       # llama.cpp Vulkan binaries and DLLs
├── models/                    # Quantized GGUF models (Q5_K_M, Q8_0)
├── setup_vulkan_llama.py      # Resumable setup script
├── run_server_q5.bat          # Launcher for Q5_K_M (16k Context)
└── run_server_q8.bat          # Launcher for Q8_0 (8k Context)
```

### Verification Logs (Vulkan Detection)
When launching the server, llama.cpp prints the hardware routing info:
```text
device_info:
  - Vulkan0 : Intel(R) Arc(TM) 130T GPU (8GB) (9045 MiB, 8337 MiB free)
  - CPU     : Intel(R) Core(TM) Ultra 5 225H
```

---

## 🛠️ How to Launch & Connect

### Step 1: Start the Local Server
Double-click either **`run_server_q5.bat`** (Recommended) or **`run_server_q8.bat`** in your workspace folder. The server will start and output:
`HTTP server listening on http://127.0.0.1:8080`

### Step 2: Use and Connect (Inference Guide)

#### 1. Quick Terminal Verification (cURL)
You can test the server using PowerShell or command prompt:
```bash
curl http://127.0.0.1:8080/v1/chat/completions `
  -H "Content-Type: application/json" `
  -d '{
    "model": "qwen",
    "messages": [
      {"role": "system", "content": "You are a senior data engineer specializing in DuckDB."},
      {"role": "user", "content": "Write a SQL query to read a gzipped Parquet file and calculate the sum of column total_sales grouped by country."}
    ]
  }'
```

#### 2. Integrating in Python (Data Pipelines / Agents)
You can programmatically query your local model using the official OpenAI client SDK:

```python
from openai import OpenAI

# Connect to your local llama.cpp server
client = OpenAI(
    base_url="http://127.0.0.1:8080/v1",
    api_key="local-server"  # Required parameter but ignored by llama.cpp
)

response = client.chat.completions.create(
    model="qwen",
    messages=[
        {"role": "system", "content": "You are an expert Data Engineer specializing in PySpark and ETL design."},
        {"role": "user", "content": "Write a boilerplate PySpark script to partition a dataframe by year/month and write to S3."}
    ],
    temperature=0.2, # Lower temperature for stable coding/SQL generation
    max_tokens=1024
)

print(response.choices[0].message.content)
```

#### 3. Connecting to IDE Extensions
*   **VS Code / Cursor (Continue Extension):** Configure the `.continue/config.json` to use `openai` provider, pointing the apiBase to `http://127.0.0.1:8080/v1`.
*   **Aider / Mentat (Terminal Coding Agents):** Set environment variables:
    ```bash
    set OPENAI_API_BASE=http://127.0.0.1:8080/v1
    set OPENAI_API_KEY=local-server
    ```
