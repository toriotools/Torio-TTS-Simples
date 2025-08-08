#!/usr/bin/env python3
"""
VERSÃO TURBO - Sistema otimizado para máxima velocidade
- Blocos maiores de texto
- Processamento otimizado
- Menos operações de I/O
- Cache de modelo TTS
"""

import subprocess
import sys
import time
import os
import signal
import webbrowser
from config import CONFIG, print_config

def check_and_start_redis():
    """Verifica Redis e inicia se necessário"""
    print("🔍 Verificando Redis...")
    
    try:
        import redis
        r = redis.Redis(host='localhost', port=6379, db=0)
        r.ping()
        print("✅ Redis rodando")
        return True
    except Exception:
        print("🚀 Iniciando Redis...")
        return start_redis_local()

def start_redis_local():
    """Inicia Redis local"""
    redis_exe = "redis-temp/redis-server.exe"
    if os.path.exists(redis_exe):
        try:
            subprocess.Popen([redis_exe], 
                           creationflags=subprocess.CREATE_NO_WINDOW,
                           stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL)
            
            # Aguardar Redis
            for i in range(5):
                try:
                    import redis
                    r = redis.Redis(host='localhost', port=6379, db=0)
                    r.ping()
                    print("✅ Redis iniciado!")
                    return True
                except:
                    time.sleep(1)
            return False
        except:
            return False
    return False

def main():
    print("🚀 TTS AUTOMATION - MODO TURBO")
    print("⚡ Otimizado para máxima velocidade!")
    print("=" * 50)
    
    # Verificar Redis
    if not check_and_start_redis():
        print("❌ Redis necessário")
        input("Pressione Enter...")
        return
    
    # Configuração
    print_config()
    
    # Abrir navegador
    url = f"http://{CONFIG['host']}:{CONFIG['port']}"
    print(f"🌐 Abrindo: {url}")
    try:
        webbrowser.open(url)
    except:
        pass
    
    print("⚡ MODO TURBO ATIVADO!")
    print("📋 Otimizações:")
    print("   • Blocos de texto maiores (800 chars)")
    print("   • Processamento de áudio otimizado")
    print("   • Menos operações de I/O")
    print("   • Cache de modelo TTS")
    print("=" * 50)
    
    # Iniciar servidor com otimizações
    try:
        import uvicorn
        from app_turbo import app
        
        uvicorn.run(
            app,
            host=CONFIG['host'],
            port=CONFIG['port'],
            reload=False,
            access_log=False,
            workers=1
        )
        
    except KeyboardInterrupt:
        print("\n🛑 Sistema parado")
    except Exception as e:
        print(f"❌ Erro: {e}")

if __name__ == "__main__":
    main()