#!/usr/bin/env python3
"""
Script INTELIGENTE - Inicia TUDO automaticamente
- Verifica e inicia Redis
- Configura sistema
- Inicia servidor e worker
- Abre navegador automaticamente
- Um clique só para usar!
"""

import subprocess
import sys
import time
import os
import signal
import webbrowser
from threading import Thread
from config import CONFIG, print_config

processes = []

def signal_handler(sig, frame):
    """Handler para Ctrl+C - termina todos os processos"""
    print("\n🛑 Encerrando sistema completo...")
    for p in processes:
        if p.poll() is None:
            try:
                p.terminate()
                p.wait(timeout=3)
            except:
                try:
                    p.kill()
                except:
                    pass
    
    # Parar Redis se foi iniciado por nós
    try:
        subprocess.run(['taskkill', '/F', '/IM', 'redis-server.exe'], 
                      capture_output=True, check=False)
    except:
        pass
    
    print("✅ Sistema encerrado")
    sys.exit(0)

def check_and_start_redis():
    """Verifica Redis e inicia automaticamente se necessário"""
    print("🔍 Verificando Redis...")
    
    try:
        import redis
        r = redis.Redis(host='localhost', port=6379, db=0)
        r.ping()
        print("✅ Redis já está rodando")
        return True
    except Exception:
        print("⚙️ Redis não encontrado, iniciando automaticamente...")
        return start_redis()

def start_redis():
    """Inicia Redis automaticamente"""
    redis_paths = [
        "redis-temp/redis-server.exe",
        "C:/Program Files/Redis/redis-server.exe",
        "C:/ProgramData/chocolatey/lib/redis-64/tools/redis-server.exe",
        "redis-server.exe"
    ]
    
    for redis_path in redis_paths:
        if os.path.exists(redis_path):
            try:
                print(f"🚀 Iniciando Redis: {redis_path}")
                redis_process = subprocess.Popen(
                    [redis_path], 
                    creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
                )
                processes.append(redis_process)
                
                # Aguardar Redis iniciar
                for i in range(10):
                    try:
                        import redis
                        r = redis.Redis(host='localhost', port=6379, db=0)
                        r.ping()
                        print("✅ Redis iniciado com sucesso!")
                        return True
                    except:
                        time.sleep(1)
                        print(f"⏳ Aguardando Redis... ({i+1}/10)")
                
                print("❌ Redis não respondeu a tempo")
                return False
                
            except Exception as e:
                print(f"❌ Erro ao iniciar Redis: {e}")
                continue
    
    # Se não encontrou Redis instalado, baixar e usar o local
    print("📥 Baixando Redis local...")
    return download_and_start_redis()

def download_and_start_redis():
    """Baixa e inicia Redis local se necessário"""
    try:
        if not os.path.exists("redis-temp/redis-server.exe"):
            print("📥 Baixando Redis...")
            import urllib.request
            import zipfile
            
            os.makedirs("redis-temp", exist_ok=True)
            
            # Download Redis
            url = "https://github.com/microsoftarchive/redis/releases/download/win-3.0.504/Redis-x64-3.0.504.zip"
            urllib.request.urlretrieve(url, "redis-temp/redis.zip")
            
            # Extrair
            with zipfile.ZipFile("redis-temp/redis.zip", 'r') as zip_ref:
                zip_ref.extractall("redis-temp/")
            
            print("✅ Redis baixado")
        
        # Iniciar Redis local
        redis_process = subprocess.Popen(
            ["redis-temp/redis-server.exe"],
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        processes.append(redis_process)
        
        # Aguardar iniciar
        for i in range(10):
            try:
                import redis
                r = redis.Redis(host='localhost', port=6379, db=0)
                r.ping()
                print("✅ Redis local iniciado!")
                return True
            except:
                time.sleep(1)
                print(f"⏳ Aguardando Redis local... ({i+1}/10)")
        
        return False
        
    except Exception as e:
        print(f"❌ Erro ao baixar/iniciar Redis: {e}")
        return False

def start_web_server():
    """Inicia o servidor web FastAPI"""
    print("🌐 Iniciando servidor web...")
    cmd = [sys.executable, "app.py"]
    # Não suprimir output para debug
    return subprocess.Popen(cmd)

def start_celery_worker():
    """Inicia o worker do Celery"""
    print("⚙️ Iniciando worker Celery...")
    cmd = [
        sys.executable, "-m", "celery", 
        "-A", "celery_app", 
        "worker", 
        "--loglevel=error",  # Menos logs
        "--concurrency=1",
        "--pool=solo" if os.name == 'nt' else "--pool=prefork"
    ]
    return subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def wait_for_server():
    """Aguarda servidor web estar pronto"""
    import urllib.request
    url = f"http://{CONFIG['host']}:{CONFIG['port']}"
    
    print(f"🔍 Testando conexão com: {url}")
    
    for i in range(30):  # 30 segundos timeout
        try:
            response = urllib.request.urlopen(url, timeout=2)
            if response.status == 200:
                print("✅ Servidor respondeu!")
                return True
        except Exception as e:
            if i % 5 == 0:
                print(f"⏳ Aguardando servidor... ({i+1}/30) - {type(e).__name__}")
            time.sleep(1)
    
    print(f"❌ Servidor não respondeu após 30 segundos")
    print(f"🔍 Tentando acessar: {url}")
    return False

def open_browser():
    """Abre o navegador automaticamente"""
    url = f"http://{CONFIG['host']}:{CONFIG['port']}"
    print(f"🌐 Abrindo navegador: {url}")
    
    try:
        webbrowser.open(url)
        return True
    except Exception as e:
        print(f"⚠️ Não foi possível abrir navegador: {e}")
        print(f"📋 Acesse manualmente: {url}")
        return False

def check_dependencies():
    """Verifica e instala dependências se necessário"""
    print("🔍 Verificando dependências...")
    
    required_packages = ['fastapi', 'uvicorn', 'TTS', 'pydub', 'celery', 'redis']
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"📦 Instalando dependências faltantes: {', '.join(missing_packages)}")
        try:
            subprocess.check_call([
                sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'
            ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print("✅ Dependências instaladas")
        except Exception as e:
            print(f"❌ Erro ao instalar dependências: {e}")
            print("💡 Execute manualmente: pip install -r requirements.txt")
            return False
    else:
        print("✅ Todas as dependências estão instaladas")
    
    return True

def main():
    print("🚀 TTS AUTOMATION - INÍCIO INTELIGENTE")
    print("🎯 Fazendo tudo automaticamente...")
    print("=" * 50)
    
    # Configurar handler para Ctrl+C
    signal.signal(signal.SIGINT, signal_handler)
    
    # Verificar dependências
    if not check_dependencies():
        input("❌ Pressione Enter para sair...")
        return
    
    try:
        # 1. Verificar/Iniciar Redis
        if not check_and_start_redis():
            print("❌ Falha ao iniciar Redis")
            return
        
        # 2. Mostrar configuração
        print_config()
        
        # 3. Iniciar servidor web
        web_process = start_web_server()
        processes.append(web_process)
        time.sleep(3)
        
        # 4. Iniciar worker Celery
        worker_process = start_celery_worker()
        processes.append(worker_process)
        time.sleep(3)
        
        # 5. Aguardar servidor estar pronto
        print("⏳ Aguardando sistema ficar pronto...")
        if not wait_for_server():
            print("❌ Servidor não respondeu")
            return
        
        # 6. Abrir navegador automaticamente
        open_browser()
        
        # 7. Sistema pronto!
        print("\n🎉 SISTEMA PRONTO PARA USO!")
        print("=" * 50)
        print("📋 O navegador deve ter aberto automaticamente")
        print(f"📋 Se não abriu, acesse: http://{CONFIG['host']}:{CONFIG['port']}")
        print("📋 Para parar o sistema: Ctrl+C")
        print("=" * 50)
        print("\n✨ Agora é só usar! Cole seu texto e gere o áudio.")
        
        # 8. Aguardar indefinidamente
        while True:
            # Verificar se algum processo morreu
            for i, p in enumerate(processes):
                if p.poll() is not None:
                    print(f"❌ Processo {i} terminou inesperadamente")
                    signal_handler(None, None)
            
            time.sleep(2)
            
    except KeyboardInterrupt:
        signal_handler(None, None)
    except Exception as e:
        print(f"❌ Erro: {e}")
        signal_handler(None, None)

if __name__ == "__main__":
    main()