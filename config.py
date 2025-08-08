import socket
import os
from contextlib import closing

# Tentar carregar .env se existir
def load_env():
    """Carrega variáveis do arquivo .env se existir"""
    env_file = '.env'
    if os.path.exists(env_file):
        print("📋 Carregando configurações do arquivo .env")
        with open(env_file, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    os.environ[key.strip()] = value.strip()

# Carregar .env na importação
load_env()

def find_free_port(start_port=9000, max_attempts=50):
    """Encontra uma porta livre a partir de start_port"""
    for port in range(start_port, start_port + max_attempts):
        try:
            with closing(socket.socket(socket.AF_INET, socket.SOCK_STREAM)) as sock:
                sock.bind(('127.0.0.1', port))
                return port
        except OSError:
            continue
    raise RuntimeError(f"Não foi possível encontrar uma porta livre entre {start_port} e {start_port + max_attempts}")

def get_config():
    """Retorna configurações do sistema"""
    # Permitir personalização via variáveis de ambiente
    host = os.getenv('TTS_HOST', '127.0.0.1')
    port = int(os.getenv('TTS_PORT', '0'))  # 0 = auto-detect
    
    # Se porta não especificada, encontrar uma livre
    if port == 0:
        port = find_free_port()
    
    return {
        'host': host,
        'port': port,
        'redis_url': os.getenv('REDIS_URL', 'redis://localhost:6379/0'),
        'debug': os.getenv('TTS_DEBUG', 'false').lower() == 'true'
    }

# Configuração global
CONFIG = get_config()

def print_config():
    """Imprime configuração atual"""
    print("⚙️ Configuração do Sistema:")
    print(f"   Host: {CONFIG['host']}")
    print(f"   Porta: {CONFIG['port']}")
    print(f"   URL: http://{CONFIG['host']}:{CONFIG['port']}")
    print(f"   Redis: {CONFIG['redis_url']}")
    print(f"   Debug: {CONFIG['debug']}")
    print("=" * 50)