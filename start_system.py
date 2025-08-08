#!/usr/bin/env python3
"""
Script para iniciar o sistema completo de TTS
Inicia tanto o servidor web quanto o worker do Celery
"""

import subprocess
import sys
import time
import os
import signal
from threading import Thread
from config import CONFIG, print_config

processes = []

def signal_handler(sig, frame):
    """Handler para Ctrl+C - termina todos os processos"""
    print("\n🛑 Encerrando sistema...")
    for p in processes:
        if p.poll() is None:  # Se processo ainda está rodando
            p.terminate()
    sys.exit(0)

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
        print("💡 Instale e inicie o Redis primeiro!")
        return False

def start_web_server():
    """Inicia o servidor web FastAPI"""
    print("🌐 Iniciando servidor web...")
    cmd = [sys.executable, "app.py"]
    return subprocess.Popen(cmd)

def start_celery_worker():
    """Inicia o worker do Celery"""
    print("⚙️ Iniciando worker Celery...")
    cmd = [
        sys.executable, "-m", "celery", 
        "-A", "celery_app", 
        "worker", 
        "--loglevel=info",
        "--concurrency=1",
        "--pool=solo" if os.name == 'nt' else "--pool=prefork"
    ]
    return subprocess.Popen(cmd)

def main():
    print("🚀 YouTube TTS Automation - Sistema Completo")
    print("=" * 50)
    
    # Mostrar configuração
    print_config()
    
    # Verificar Redis
    if not check_redis():
        return
    
    # Configurar handler para Ctrl+C
    signal.signal(signal.SIGINT, signal_handler)
    
    try:
        # Iniciar servidor web
        web_process = start_web_server()
        processes.append(web_process)
        time.sleep(2)  # Aguardar servidor iniciar
        
        # Iniciar worker Celery
        worker_process = start_celery_worker()
        processes.append(worker_process)
        time.sleep(2)  # Aguardar worker iniciar
        
        print("\n🎉 Sistema iniciado com sucesso!")
        print(f"📋 Acesse: http://{CONFIG['host']}:{CONFIG['port']}")
        print("📋 Para parar: Ctrl+C")
        print("=" * 50)
        
        # Aguardar processos
        while True:
            # Verificar se algum processo morreu
            for i, p in enumerate(processes):
                if p.poll() is not None:
                    print(f"❌ Processo {i} terminou inesperadamente")
                    signal_handler(None, None)
            
            time.sleep(1)
            
    except KeyboardInterrupt:
        signal_handler(None, None)
    except Exception as e:
        print(f"❌ Erro: {e}")
        signal_handler(None, None)

if __name__ == "__main__":
    main()