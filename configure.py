#!/usr/bin/env python3
"""
Script de configuração interativa do sistema TTS
Permite personalizar host, porta e outras configurações
"""

import os
import socket
from contextlib import closing

def find_free_port(start_port=9000):
    """Encontra uma porta livre"""
    for port in range(start_port, start_port + 50):
        try:
            with closing(socket.socket(socket.AF_INET, socket.SOCK_STREAM)) as sock:
                sock.bind(('127.0.0.1', port))
                return port
        except OSError:
            continue
    return start_port

def get_local_ip():
    """Obtém o IP local da máquina"""
    try:
        # Conectar a um endereço externo para descobrir IP local
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except:
        return "127.0.0.1"

def configure_system():
    """Configuração interativa do sistema"""
    print("🔧 Configuração do Sistema TTS")
    print("=" * 40)
    
    # Detectar configurações atuais
    current_host = os.getenv('TTS_HOST', '127.0.0.1')
    current_port = os.getenv('TTS_PORT', '0')
    local_ip = get_local_ip()
    free_port = find_free_port()
    
    print(f"📋 Configurações atuais:")
    print(f"   Host: {current_host}")
    print(f"   Porta: {current_port} (0 = auto-detectar)")
    print(f"   IP local detectado: {local_ip}")
    print(f"   Porta livre sugerida: {free_port}")
    print()
    
    # Opções de configuração
    print("🎯 Opções de configuração:")
    print("1. Apenas local (127.0.0.1) - Padrão")
    print("2. Rede local (0.0.0.0) - Acessível de outros computadores")
    print("3. IP específico - Personalizado")
    print("4. Manter configuração atual")
    print()
    
    choice = input("Escolha uma opção (1-4): ").strip()
    
    # Configurar host
    if choice == "1":
        host = "127.0.0.1"
        print("✅ Configurado para acesso apenas local")
    elif choice == "2":
        host = "0.0.0.0"
        print("✅ Configurado para acesso na rede local")
        print(f"   Outros computadores poderão acessar via: http://{local_ip}:PORTA")
    elif choice == "3":
        host = input(f"Digite o IP desejado (atual: {current_host}): ").strip()
        if not host:
            host = current_host
        print(f"✅ Configurado para IP: {host}")
    else:
        host = current_host
        print("✅ Mantendo configuração atual")
    
    # Configurar porta
    print()
    port_choice = input(f"Porta específica ou auto-detectar? (número/auto) [auto]: ").strip().lower()
    
    if port_choice and port_choice != "auto" and port_choice.isdigit():
        port = port_choice
        print(f"✅ Porta configurada: {port}")
    else:
        port = "0"
        print("✅ Porta será detectada automaticamente")
    
    # Salvar configuração
    env_content = f"""# Configurações do Sistema TTS
# Gerado automaticamente pelo configure.py

TTS_HOST={host}
TTS_PORT={port}
REDIS_URL=redis://localhost:6379/0
TTS_DEBUG=false
"""
    
    with open('.env', 'w') as f:
        f.write(env_content)
    
    print()
    print("💾 Configuração salva em .env")
    print("🚀 Execute agora: python start_system.py")
    
    # Mostrar URL de acesso
    if port == "0":
        port_display = f"{free_port} (detectada automaticamente)"
    else:
        port_display = port
    
    print()
    print("📋 URLs de acesso:")
    if host == "127.0.0.1":
        print(f"   Local: http://127.0.0.1:{port_display}")
    elif host == "0.0.0.0":
        print(f"   Local: http://127.0.0.1:{port_display}")
        print(f"   Rede: http://{local_ip}:{port_display}")
    else:
        print(f"   Personalizado: http://{host}:{port_display}")

if __name__ == "__main__":
    try:
        configure_system()
    except KeyboardInterrupt:
        print("\n❌ Configuração cancelada")
    except Exception as e:
        print(f"❌ Erro na configuração: {e}")