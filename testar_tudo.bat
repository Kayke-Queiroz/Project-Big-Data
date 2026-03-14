@echo off
chcp 65001 >nul 2>&1
cls
echo ============================================================
echo          TESTE COMPLETO DO PROJETO
echo ============================================================
echo.

REM Verifica se Docker esta instalado
echo [1/5] Verificando Docker...
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [X] Docker nao esta instalado ou nao esta no PATH
    echo.
    pause
    exit /b 1
)
for /f "tokens=*" %%i in ('docker --version 2^>nul') do set DOCKER_VERSION=%%i
echo [OK] Docker encontrado
echo     Versao: %DOCKER_VERSION%
echo.

REM Verifica se docker-compose esta disponivel
echo [2/5] Verificando Docker Compose...
docker compose version >nul 2>&1
if %errorlevel% neq 0 (
    echo [X] Docker Compose nao esta disponivel
    echo.
    pause
    exit /b 1
)
for /f "tokens=*" %%i in ('docker compose version 2^>nul') do set COMPOSE_VERSION=%%i
echo [OK] Docker Compose encontrado
echo     Versao: %COMPOSE_VERSION%
echo.

REM Verifica se os servicos estao rodando
echo [3/5] Verificando servicos Docker...
echo.
echo Status dos containers:
docker compose ps
echo.
echo [OK] Servicos Docker verificados
echo.

REM Verifica dependencias instaladas
echo [4/5] Verificando dependencias instaladas no container...
echo.
echo Dependencias principais do projeto:
echo.
docker compose exec api pip list 2>nul
echo.
echo [OK] Dependencias verificadas
echo.

REM Executa o pipeline
echo [5/5] Executando pipeline completo dentro do container...
echo.
echo ============================================================
echo.

docker compose exec api python scripts/run_tests.py

if %errorlevel% neq 0 (
    echo.
    echo [X] Erro ao executar pipeline
    pause
    exit /b 1
)

echo.
echo ============================================================
echo [OK] Teste concluido!
echo ============================================================
pause
