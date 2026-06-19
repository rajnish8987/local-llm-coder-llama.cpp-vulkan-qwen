import os
import sys
import urllib.request
import urllib.error
import json
import zipfile
import shutil
import time
import socket

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BIN_DIR = os.path.join(BASE_DIR, "bin")
MODELS_DIR = os.path.join(BASE_DIR, "models")
TEMP_ZIP = os.path.join(BASE_DIR, "llama_vulkan_temp.zip")

# Model URLs
Q5_URL = "https://huggingface.co/Qwen/Qwen2.5-Coder-7B-Instruct-GGUF/resolve/main/qwen2.5-coder-7b-instruct-q5_k_m.gguf"
Q8_URL = "https://huggingface.co/Qwen/Qwen2.5-Coder-7B-Instruct-GGUF/resolve/main/qwen2.5-coder-7b-instruct-q8_0.gguf"

def make_dirs():
    print("Creating directories...")
    os.makedirs(BIN_DIR, exist_ok=True)
    os.makedirs(MODELS_DIR, exist_ok=True)
    print(f"Directories verified:\n  - Bin: {BIN_DIR}\n  - Models: {MODELS_DIR}")

def fetch_latest_llama_vulkan_url():
    print("Querying GitHub API for the latest llama.cpp Vulkan release...")
    api_url = "https://api.github.com/repos/ggml-org/llama.cpp/releases/latest"
    req = urllib.request.Request(api_url, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req, timeout=15) as response:
            data = json.loads(response.read().decode())
            assets = data.get("assets", [])
            tag_name = data.get("tag_name", "latest")
            print(f"Latest release found: {tag_name}")
            for asset in assets:
                name = asset.get("name", "")
                if name.endswith("-bin-win-vulkan-x64.zip"):
                    download_url = asset.get("browser_download_url")
                    print(f"Found Vulkan asset: {name}")
                    return download_url
            raise Exception("Could not find a release file matching '*bin-win-vulkan-x64.zip' in latest release assets.")
    except Exception as e:
        print(f"Error fetching latest release info: {e}")
        # fallback link if GitHub API limit is reached or fails
        fallback_url = "https://github.com/ggml-org/llama.cpp/releases/download/b3100/llama-b3100-bin-win-vulkan-x64.zip"
        print(f"Using fallback release URL: {fallback_url}")
        return fallback_url

def download_file(url, filepath):
    print(f"\nDownloading: {url} -> {filepath}")
    headers = {'User-Agent': 'Mozilla/5.0'}
    
    # Try fetching remote size to skip or check range support
    remote_size = 0
    try:
        req_head = urllib.request.Request(url, method='HEAD', headers=headers)
        with urllib.request.urlopen(req_head, timeout=15) as head_res:
            remote_size = int(head_res.getheader('Content-Length', 0))
            print(f"Remote file size: {remote_size / (1024**3):.3f} GB")
    except Exception as e:
        print(f"Warning: Failed to fetch remote file size: {e}")
        
    existing_size = 0
    if os.path.exists(filepath):
        existing_size = os.path.getsize(filepath)
        if remote_size > 0:
            if existing_size == remote_size:
                print("File fully downloaded. Skipping download.")
                return
            elif existing_size > remote_size:
                print("Existing file is larger than remote file. Deleting and restarting...")
                os.remove(filepath)
                existing_size = 0
            else:
                print(f"Resuming download from {existing_size / (1024**3):.3f} GB...")
        else:
            print("Existing file size cannot be verified. Deleting and restarting to be safe...")
            os.remove(filepath)
            existing_size = 0

    max_retries = 10
    retry_delay = 5
    downloaded = existing_size
    
    while downloaded < remote_size or remote_size == 0:
        try:
            req = urllib.request.Request(url, headers=headers)
            if downloaded > 0:
                req.add_header('Range', f'bytes={downloaded}-')
                
            with urllib.request.urlopen(req, timeout=30) as response:
                status = response.status if hasattr(response, 'status') else 206
                # If HTTP status is 200 instead of 206, the server ignores the range and starts over
                if status == 200 and downloaded > 0:
                    print("Server does not support range requests. Downloading from start...")
                    downloaded = 0
                    mode = 'wb'
                else:
                    mode = 'ab' if downloaded > 0 else 'wb'
                    
                block_size = 1024 * 1024  # 1MB blocks
                last_reported = 0
                with open(filepath, mode) as f:
                    while True:
                        try:
                            buffer = response.read(block_size)
                        except (socket.timeout, ConnectionResetError) as e:
                            # Let it fall through to the outer try-except connection error handler
                            raise e
                            
                        if not buffer:
                            break
                        f.write(buffer)
                        downloaded += len(buffer)
                        
                        if remote_size > 0:
                            percent = int(downloaded * 100 / remote_size)
                            if percent >= last_reported + 1:  # report every 1% to keep terminal alive
                                last_reported = percent
                                print(f"Downloaded: {percent}% ({downloaded / (1024**3):.3f}/{remote_size / (1024**3):.3f} GB)", flush=True)
                        else:
                            print(f"Downloaded: {downloaded / (1024**2):.2f} MB", end='\r', flush=True)
                            
            if downloaded >= remote_size and remote_size > 0:
                break
                
        except Exception as e:
            print(f"\nConnection error or stall: {e}. Retrying in {retry_delay} seconds...")
            time.sleep(retry_delay)
            max_retries -= 1
            if max_retries <= 0:
                print("Max retries reached. Download failed.")
                sys.exit(1)
            # Recheck file size before resuming
            if os.path.exists(filepath):
                downloaded = os.path.getsize(filepath)
    print("Download complete!")

def extract_llama_binaries():
    print(f"\nExtracting {TEMP_ZIP} to {BIN_DIR}...")
    if not os.path.exists(TEMP_ZIP):
        print(f"Error: Temporary ZIP file {TEMP_ZIP} not found.")
        return
    
    with zipfile.ZipFile(TEMP_ZIP, 'r') as zip_ref:
        # Extract files directly to bin
        for member in zip_ref.namelist():
            filename = os.path.basename(member)
            if not filename:
                continue
            # Copy file to bin directory (ignoring internal ZIP folder structures)
            source = zip_ref.open(member)
            target_path = os.path.join(BIN_DIR, filename)
            with open(target_path, "wb") as target:
                shutil.copyfileobj(source, target)
    
    print("Extraction complete. Deleting temporary ZIP file...")
    try:
        os.remove(TEMP_ZIP)
    except Exception as e:
        print(f"Could not remove temporary zip file: {e}")

def create_batch_files():
    print("\nCreating launch batch files...")
    
    # Q5 Batch File
    q5_batch_path = os.path.join(BASE_DIR, "run_server_q5.bat")
    q5_content = f"""@echo off
title llama.cpp Server (Qwen 7B Q5_K_M)
echo =======================================================================
echo Starting llama.cpp Server using Qwen2.5-Coder-7B-Instruct (Q5_K_M)
echo Backend: Vulkan (GPU Hardware Acceleration)
echo VRAM profile: ~5.15 GB (Excellent for 8GB VRAM)
echo Context size: 16,384 tokens
echo API Endpoint: http://127.0.0.1:8080/v1
echo =======================================================================
cd /d "%~dp0"
bin\\llama-server.exe -m models\\qwen2.5-coder-7b-instruct-q5_k_m.gguf -ngl 99 -c 16384 -np 1 --port 8080 --host 127.0.0.1
pause
"""
    with open(q5_batch_path, 'w', newline='\r\n') as f:
        f.write(q5_content)
    print(f"Created: {q5_batch_path}")
    
    # Q8 Batch File
    q8_batch_path = os.path.join(BASE_DIR, "run_server_q8.bat")
    q8_content = f"""@echo off
title llama.cpp Server (Qwen 7B Q8_0)
echo =======================================================================
echo Starting llama.cpp Server using Qwen2.5-Coder-7B-Instruct (Q8_0)
echo Backend: Vulkan (GPU Hardware Acceleration)
echo VRAM profile: ~7.7 GB (Caution: Tight fit on 8GB VRAM)
echo Context size: 8192 tokens (Restricted to prevent GPU VRAM overflow)
echo API Endpoint: http://127.0.0.1:8080/v1
echo =======================================================================
cd /d "%~dp0"
bin\\llama-server.exe -m models\\qwen2.5-coder-7b-instruct-q8_0.gguf -ngl 99 -c 8192 -np 1 --port 8080 --host 127.0.0.1
pause
"""
    with open(q8_batch_path, 'w', newline='\r\n') as f:
        f.write(q8_content)
    print(f"Created: {q8_batch_path}")

def main():
    print("Starting llama.cpp + Vulkan Local LLM Setup")
    print("==========================================")
    make_dirs()
    
    # Download llama.cpp Vulkan release
    vulkan_url = fetch_latest_llama_vulkan_url()
    download_file(vulkan_url, TEMP_ZIP)
    extract_llama_binaries()
    
    # Download Q5 model
    download_file(Q5_URL, os.path.join(MODELS_DIR, "qwen2.5-coder-7b-instruct-q5_k_m.gguf"))
    
    # Download Q8 model
    download_file(Q8_URL, os.path.join(MODELS_DIR, "qwen2.5-coder-7b-instruct-q8_0.gguf"))
    
    # Generate batch launch scripts
    create_batch_files()
    
    print("\nSetup completed successfully!")
    print("You can run 'run_server_q5.bat' or 'run_server_q8.bat' to start your local Vulkan LLM server.")

if __name__ == "__main__":
    main()
