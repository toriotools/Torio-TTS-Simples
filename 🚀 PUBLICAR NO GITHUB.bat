@echo off
chcp 65001 >nul
title 🚀 Publicação Automática no GitHub

echo.
echo ████████╗ ██████╗ ██████╗ ██╗ ██████╗     ████████╗████████╗███████╗
echo ╚══██╔══╝██╔═══██╗██╔══██╗██║██╔═══██╗    ╚══██╔══╝╚══██╔══╝██╔════╝
echo    ██║   ██║   ██║██████╔╝██║██║   ██║       ██║      ██║   ███████╗
echo    ██║   ██║   ██║██╔══██╗██║██║   ██║       ██║      ██║   ╚════██║
echo    ██║   ╚██████╔╝██║  ██║██║╚██████╔╝       ██║      ██║   ███████║
echo    ╚═╝    ╚═════╝ ╚═╝  ╚═╝╚═╝ ╚═════╝        ╚═╝      ╚═╝   ╚══════╝
echo.
echo 🚀 PUBLICAÇÃO AUTOMÁTICA NO GITHUB
echo ===================================
echo.

cd /d "%~dp0"

echo 🔍 Verificando Git...
git --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Git não está instalado!
    echo 💡 Instale Git: https://git-scm.com/downloads
    pause
    exit /b 1
)
echo ✅ Git encontrado

echo.
echo 🔍 Verificando GitHub CLI...
gh --version >nul 2>&1
if errorlevel 1 (
    echo ⚠️ GitHub CLI não encontrado
    echo 💡 Instale: https://cli.github.com/
    echo 📋 Continuando sem GitHub CLI...
) else (
    echo ✅ GitHub CLI encontrado
)

echo.
echo 📁 Inicializando repositório Git...
if not exist .git (
    git init
    echo ✅ Repositório inicializado
) else (
    echo ✅ Repositório já existe
)

echo.
echo 📝 Adicionando arquivos...
git add .
git status

echo.
echo 💬 Fazendo commit...
git commit -m "Initial commit: Professional TTS system with queue management"

echo.
echo 🌐 Configurando remote do GitHub...
git remote remove origin >nul 2>&1
git remote add origin https://github.com/toriotools/Torio-TTS-Simples.git
git branch -M main

echo.
echo 🚀 Enviando para GitHub...
echo ⚠️ Você pode precisar fazer login no GitHub
git push -u origin main

if errorlevel 1 (
    echo.
    echo ❌ Erro no push - configuração manual necessária
    echo 📋 Passos manuais:
    echo    1. Acesse: https://github.com/toriotools
    echo    2. Crie repositório: Torio-TTS-Simples
    echo    3. Execute: git push -u origin main
    echo.
) else (
    echo.
    echo 🎉 PROJETO PUBLICADO COM SUCESSO!
    echo ================================
    echo 🌐 URL: https://github.com/toriotools/Torio-TTS-Simples
    echo 💰 Doações: https://ko-fi.com/toriotools
    echo.
    echo 📋 Próximos passos:
    echo    1. Verificar README no GitHub
    echo    2. Configurar About e Topics
    echo    3. Habilitar Issues e Discussions
    echo    4. Promover o projeto
    echo.
    
    echo 🌐 Abrindo repositório no navegador...
    start https://github.com/toriotools/Torio-TTS-Simples
)

echo.
pause