#!/usr/bin/env python3
"""
Script SIMPLES e ROBUSTO - Inicia sistema passo a passo
Mostra erros e testa cada componente
"""

import subprocess
import sys
import time
import os
import signal
import webbrowser
from config import CONFIG, print_config

def test_imports():
    """Testa se todas as dependências estão instaladas"""
    print("🔍 Testando importações...")
    
    try:
        import fastapi
        print("✅ FastAPI")
    except ImportError:
        print("❌ FastAPI não encontrado")
        return False
    
    try:
        import uvicorn
        print("✅ Uvicorn")
    except ImportError:
        print("❌ Uvicorn não encontrado")
        return False
    
    try:
        import TTS
        print("✅ TTS")
    except ImportError:
        print("❌ TTS não encontrado")
        return False
    
    try:
        import redis
        print("✅ Redis")
    except ImportError:
        print("❌ Redis não encontrado")
        return False
    
    return True

def start_redis_simple():
    """Inicia Redis de forma simples"""
    print("🔍 Verificando Redis...")
    
    # Testar se Redis já está rodando
    try:
        import redis
        r = redis.Redis(host='localhost', port=6379, db=0)
        r.ping()
        print("✅ Redis já está rodando")
        return True
    except:
        pass
    
    # Tentar iniciar Redis local
    redis_exe = "redis-temp/redis-server.exe"
    if os.path.exists(redis_exe):
        print("🚀 Iniciando Redis local...")
        try:
            # Iniciar Redis em background
            subprocess.Popen([redis_exe], 
                           creationflags=subprocess.CREATE_NO_WINDOW,
                           stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL)
            
            # Aguardar Redis iniciar
            for i in range(10):
                try:
                    r = redis.Redis(host='localhost', port=6379, db=0)
                    r.ping()
                    print("✅ Redis iniciado!")
                    return True
                except:
                    time.sleep(1)
                    print(f"⏳ Aguardando Redis... {i+1}/10")
            
            print("❌ Redis não respondeu")
            return False
            
        except Exception as e:
            print(f"❌ Erro ao iniciar Redis: {e}")
            return False
    else:
        print("❌ Redis não encontrado em redis-temp/")
        print("💡 Execute primeiro: python start_all.py (para baixar Redis)")
        return False

def test_server():
    """Testa se consegue iniciar o servidor"""
    print("🧪 Testando servidor...")
    
    try:
        # Importar app para testar
        from app import app
        print("✅ App importado com sucesso")
        return True
    except Exception as e:
        print(f"❌ Erro ao importar app: {e}")
        return False

def start_server_simple():
    """Inicia servidor de forma simples"""
    print("🚀 Iniciando servidor...")
    
    try:
        # Usar uvicorn diretamente
        import uvicorn
        
        print(f"📋 Servidor será iniciado em: http://{CONFIG['host']}:{CONFIG['port']}")
        print("📋 Para parar: Ctrl+C")
        print("=" * 50)
        
        # Iniciar servidor (bloqueia aqui)
        uvicorn.run(
            "app:app",
            host=CONFIG['host'],
            port=CONFIG['port'],
            reload=False,
            access_log=False
        )
        
    except KeyboardInterrupt:
        print("\n🛑 Servidor parado pelo usuário")
    except Exception as e:
        print(f"❌ Erro no servidor: {e}")

def main():
    print("🚀 TTS AUTOMATION - INÍCIO SIMPLES")
    print("🎯 Testando cada componente...")
    print("=" * 50)
    
    # 1. Testar importações
    if not test_imports():
        print("\n❌ Instale as dependências primeiro:")
        print("pip install -r requirements.txt")
        input("Pressione Enter para sair...")
        return
    
    # 2. Mostrar configuração
    print_config()
    
    # 3. Iniciar Redis
    if not start_redis_simple():
        print("\n❌ Redis é necessário para o sistema funcionar")
        input("Pressione Enter para sair...")
        return
    
    # 4. Testar servidor
    if not test_server():
        print("\n❌ Erro ao carregar aplicação")
        input("Pressione Enter para sair...")
        return
    
    # 5. Abrir navegador
    url = f"http://{CONFIG['host']}:{CONFIG['port']}"
    print(f"\n🌐 Abrindo navegador: {url}")
    try:
        webbrowser.open(url)
    except:
        print("⚠️ Não foi possível abrir navegador automaticamente")
    
    print(f"📋 Acesse: {url}")
    
    # 6. Iniciar servidor (bloqueia aqui)
    start_server_simple()

if __name__ == "__main__":
    main()