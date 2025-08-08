@echo off
chcp 65001 >nul
title 🚀 TTS Automation - Início Inteligente

echo.
echo ████████╗████████╗███████╗    ████████╗████████╗███████╗
echo ╚══██╔══╝╚══██╔══╝██╔════╝    ╚══██╔══╝╚══██╔══╝██╔════╝
echo    ██║      ██║   ███████╗       ██║      ██║   ███████╗
echo    ██║      ██║   ╚════██║       ██║      ██║   ╚════██║
echo    ██║      ██║   ███████║       ██║      ██║   ███████║
echo    ╚═╝      ╚═╝   ╚══════╝       ╚═╝      ╚═╝   ╚══════╝
echo.
echo 🎯 SISTEMA INTELIGENTE - TUDO AUTOMÁTICO
echo ==========================================
echo.

cd /d "%~dp0"

echo 🔍 Verificando Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python não encontrado!
    echo 💡 Instale Python 3.8+ primeiro
    pause
    exit /b 1
)

echo ✅ Python encontrado
echo 🚀 Iniciando sistema completo...
echo.

python start_turbo.py

echo.
echo 🛑 Sistema encerrado
pause