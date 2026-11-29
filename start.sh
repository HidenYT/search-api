#!/usr/bin/env bash
set -euo pipefail

# ============================================
# search api - start script (Linux, macOS)
# ============================================

cd "$(cd "$(dirname "$0")" && pwd -P)"

DOCKER="docker compose"
UV="uv"

echo "[0/6] Checking prerequisites..."

$DOCKER version >/dev/null 2>&1 || {
    echo "ERROR: docker compose is not installed or Docker Desktop is not running"
    exit 1
}

$UV --version >/dev/null 2>&1 || {
    echo "ERROR: uv is not installed or not in PATH"
    exit 1
}

echo "[1/6] Setting up Python virtual environment (.venv)..."

if [ ! -d ".venv" ]; then
    $UV venv || {
        echo "ERROR: uv venv failed"
        exit 1
    }
fi

source .venv/bin/activate

$UV sync --frozen || {
    echo "ERROR: uv sync --frozen failed"
    exit 1
}

echo "[2/6] Starting containers: api, db, qdrant, ollama"

$DOCKER up -d --build

echo "[3/6] Running SQL migrations (alembic upgrade head)"

$UV run alembic upgrade head || {
    echo "ERROR: migrations failed"
    exit 1
}

echo "migrations applied."

echo "[4/6] Creating qdrant collection"

$UV run python -m search_api.db.vector.qdrant.init_qdrant || {
    echo "ERROR: qdrant collection creation failed"
    exit 1
}

echo "qdrant collection ready."

echo "[5/6] Pulling ollama model qwen3-embedding:0.6b"

if command -v ollama >/dev/null 2>&1; then
    ollama pull qwen3-embedding:0.6b || {
        echo "ERROR: ollama model pull failed"
        exit 1
    }
else
    $UV run python -c 'import urllib.request,json; data=json.dumps({"name":"qwen3-embedding:0.6b"}).encode(); req=urllib.request.Request("http://localhost:11434/api/pull", data=data, headers={"Content-Type":"application/json"}, method="POST"); print(urllib.request.urlopen(req, timeout=600).read().decode())' || {
        echo "ERROR: ollama model pull failed"
        exit 1
    }
fi

echo "ollama model ready."

echo "[6/6] Finished"
echo "============================================"
echo "Project started successfully"
echo "API:   http://localhost:8000"
echo "DB:    localhost:5432"
echo "Qdrant: http://localhost:6333"
echo "Ollama: http://localhost:11434"
echo "============================================"
