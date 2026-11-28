@echo off
rem ============================================
rem  search api - start script (Windows)
rem ============================================

cd /d "%~dp0"

set DOCKER=docker compose
set UV=uv

echo [0/6] Checking prerequisites...
%DOCKER% version >nul 2>&1 || (echo ERROR: docker is not installed or not in PATH && exit /b 1)
%UV% --version >nul 2>&1 || (echo ERROR: uv is not installed or not in PATH && exit /b 1)

echo [1/6] Setting up Python virtual environment (.venv)...
if not exist ".venv" (
    %UV% venv || (echo ERROR: uv venv failed && exit /b 1)
)
call .venv\Scripts\activate.bat || (echo ERROR: failed to activate .venv && exit /b 1)
%UV% sync --frozen || (echo ERROR: uv sync --frozen failed && exit /b 1)

echo [2/6] Starting containers: api, db, qdrant, ollama
%DOCKER% up --build -d
if errorlevel 1 (
    echo ERROR: docker compose up --build failed
    exit /b 1
)

echo [3/6] Running SQL migrations (alembic upgrade head)
%UV% run alembic upgrade head || (echo ERROR: migrations failed && exit /b 1)
echo migrations applied.

echo [4/6] Creating qdrant collection (python -m search_api.db.vector.qdrant.init_qdrant)
%UV% run python -m search_api.db.vector.qdrant.init_qdrant || (echo ERROR: qdrant collection creation failed && exit /b 1)
echo qdrant collection ready.

echo [5/6] Pulling ollama model qwen3-embedding:0.6b
where ollama >nul 2>&1
if errorlevel 1 (
    %UV% run python -c "import urllib.request,json; data=json.dumps({'name':'qwen3-embedding:0.6b'}).encode(); req=urllib.request.Request('http://localhost:11434/api/pull', data=data, headers={'Content-Type':'application/json'}, method='POST'); print(urllib.request.urlopen(req, timeout=600).read().decode())" || (echo ERROR: ollama model pull failed && exit /b 1)
) else (
    ollama pull qwen3-embedding:0.6b || (echo ERROR: ollama model pull failed && exit /b 1)
)
echo ollama model ready.

echo [6/6] Finished
echo ============================================
echo  Project started successfully
echo  API:   http://localhost:8000
echo  DB:    localhost:5432
echo  Qdrant: http://localhost:6333
echo  Ollama: http://localhost:11434
echo ============================================

exit /b 0
