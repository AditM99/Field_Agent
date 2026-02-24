#!/usr/bin/env bash
# FieldBrain setup script
set -e

echo "=== FieldBrain Setup ==="

# 1. Install Ollama (Linux/macOS)
if ! command -v ollama &> /dev/null; then
    echo "[1/5] Installing Ollama..."
    curl -fsSL https://ollama.com/install.sh | sh
else
    echo "[1/5] Ollama already installed — skipping"
fi

# 2. Start Ollama server in background if not running
if ! pgrep -x "ollama" > /dev/null; then
    echo "[2/5] Starting Ollama server..."
    ollama serve &
    sleep 3
else
    echo "[2/5] Ollama server already running — skipping"
fi

# 3. Pull required models
echo "[3/5] Pulling phi3:mini (this may take a few minutes)..."
ollama pull phi3:mini

echo "      Pulling nomic-embed-text..."
ollama pull nomic-embed-text

# 4. Install Python dependencies
echo "[4/5] Installing Python dependencies..."
pip install -r requirements.txt

# 5. Generate catalog + FAISS index
echo "[5/5] Building parts catalog and FAISS index..."
python data/generate_catalog.py
python rag/embedder.py

echo ""
echo "=== Setup complete! Run: python main.py ==="
