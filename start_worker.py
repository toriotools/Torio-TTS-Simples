#!/usr/bin/env python3
"""
Script para iniciar o worker do Celery
Execute este script em um terminal separado
"""

import subprocess
import sys
import os

def check_redis():
    """Verifica se Redis está rodando"""
    try:
        import redis
        r = redis.Redis(host='localhost', port=6379, db=0)
        r.ping()
        print("✅ Redis está rodando")
        return True
    except Exception as e:
        print(f"❌ Redis não está rodando: {e}")
        print("💡 Instale e inicie o Redis:")
        print("   Windows: https://redis.io/docs/getting-started/installation/install-redis-on-windows/")
        print("   Linux: sudo apt install redis-server && sudo systemctl start redis")
        print("   Mac: brew install redis && brew services start redis")
        return False

def start_worker():
    """Inicia o worker do Celery"""
    if not check_redis():
        return False
    
    print("🚀 Iniciando worker do Celery...")
    print("📋 Para parar: Ctrl+C")
    print("=" * 50)
    
    try:
        # Comando para iniciar o worker
        cmd = [
            sys.executable, "-m", "celery", 
            "-A", "celery_app", 
            "worker", 
            "--loglevel=info",
            "--concurrency=1",  # Processar um job por vez
            "--pool=solo" if os.name == 'nt' else "--pool=prefork"  # Windows usa solo
        ]
        
        subprocess.run(cmd)
        
    except KeyboardInterrupt:
        print("\n🛑 Worker interrompido pelo usuário")
    except Exception as e:
        print(f"❌ Erro ao iniciar worker: {e}")
        return False
    
    return True

if __name__ == "__main__":
    start_worker()