#!/usr/bin/env python3
"""
Script automático para publicar o projeto no GitHub
Execute este script e ele fará tudo automaticamente!
"""

import subprocess
import sys
import os
import json
import getpass

def run_command(command, check=True):
    """Executa comando e mostra output"""
    print(f"🔄 Executando: {command}")
    try:
        result = subprocess.run(command, shell=True, check=check, 
                              capture_output=True, text=True)
        if result.stdout:
            print(f"✅ {result.stdout.strip()}")
        return result
    except subprocess.CalledProcessError as e:
        print(f"❌ Erro: {e}")
        if e.stderr:
            print(f"❌ {e.stderr.strip()}")
        return None

def check_git_installed():
    """Verifica se Git está instalado"""
    result = run_command("git --version", check=False)
    if result and result.returncode == 0:
        print("✅ Git está instalado")
        return True
    else:
        print("❌ Git não está instalado!")
        print("💡 Instale Git: https://git-scm.com/downloads")
        return False

def check_github_cli():
    """Verifica se GitHub CLI está instalado"""
    result = run_command("gh --version", check=False)
    if result and result.returncode == 0:
        print("✅ GitHub CLI está instalado")
        return True
    else:
        print("⚠️ GitHub CLI não está instalado")
        print("💡 Instale: https://cli.github.com/")
        return False

def setup_git_config():
    """Configura Git se necessário"""
    print("\n🔧 Configurando Git...")
    
    # Verificar se já está configurado
    name_result = run_command("git config --global user.name", check=False)
    email_result = run_command("git config --global user.email", check=False)
    
    if not name_result or not name_result.stdout.strip():
        name = input("📝 Digite seu nome para Git: ")
        run_command(f'git config --global user.name "{name}"')
    
    if not email_result or not email_result.stdout.strip():
        email = input("📧 Digite seu email para Git: ")
        run_command(f'git config --global user.email "{email}"')

def init_git_repo():
    """Inicializa repositório Git"""
    print("\n📁 Inicializando repositório Git...")
    
    if os.path.exists('.git'):
        print("✅ Repositório Git já existe")
        return True
    
    result = run_command("git init")
    if result:
        run_command("git add .")
        run_command('git commit -m "Initial commit: Professional TTS system with queue management"')
        return True
    return False

def create_github_repo():
    """Cria repositório no GitHub"""
    print("\n🌐 Criando repositório no GitHub...")
    
    repo_name = "Torio-TTS-Simples"
    description = "Professional Text-to-Speech system for content creators with perfect voice tone preservation and real-time queue management"
    
    # Tentar usar GitHub CLI
    if check_github_cli():
        print("🔑 Fazendo login no GitHub CLI...")
        run_command("gh auth login")
        
        print("📝 Criando repositório...")
        cmd = f'gh repo create toriotools/{repo_name} --public --description "{description}" --clone=false'
        result = run_command(cmd, check=False)
        
        if result and result.returncode == 0:
            print("✅ Repositório criado com sucesso!")
            return True
    
    # Fallback: instruções manuais
    print("⚠️ Não foi possível criar automaticamente")
    print("📋 Crie manualmente:")
    print("1. Acesse: https://github.com/toriotools")
    print("2. Clique 'New repository'")
    print(f"3. Nome: {repo_name}")
    print(f"4. Descrição: {description}")
    print("5. Marque 'Public'")
    print("6. Clique 'Create repository'")
    
    input("⏳ Pressione Enter após criar o repositório...")
    return True

def push_to_github():
    """Faz push para GitHub"""
    print("\n🚀 Enviando arquivos para GitHub...")
    
    repo_url = "https://github.com/toriotools/Torio-TTS-Simples.git"
    
    # Adicionar remote
    run_command(f"git remote add origin {repo_url}", check=False)
    
    # Configurar branch principal
    run_command("git branch -M main")
    
    # Push
    result = run_command("git push -u origin main", check=False)
    
    if result and result.returncode == 0:
        print("✅ Arquivos enviados com sucesso!")
        return True
    else:
        print("⚠️ Erro no push - pode precisar de autenticação")
        print("💡 Configure suas credenciais do GitHub")
        return False

def configure_repo_settings():
    """Configura settings do repositório"""
    print("\n⚙️ Configurando repositório...")
    
    if check_github_cli():
        # Adicionar topics
        topics = ["tts", "text-to-speech", "python", "fastapi", "content-creation", 
                 "youtube", "spanish", "voice-synthesis", "open-source"]
        
        for topic in topics:
            run_command(f"gh repo edit toriotools/Torio-TTS-Simples --add-topic {topic}", check=False)
        
        print("✅ Topics adicionadas")
        
        # Habilitar features
        run_command("gh repo edit toriotools/Torio-TTS-Simples --enable-issues", check=False)
        run_command("gh repo edit toriotools/Torio-TTS-Simples --enable-wiki", check=False)
        
        print("✅ Features habilitadas")
    else:
        print("📋 Configure manualmente no GitHub:")
        print("- Adicionar topics: tts, text-to-speech, python, fastapi")
        print("- Habilitar Issues e Discussions")
        print("- Configurar About section")

def main():
    """Função principal"""
    print("🚀 PUBLICAÇÃO AUTOMÁTICA NO GITHUB")
    print("=" * 50)
    
    # Verificar pré-requisitos
    if not check_git_installed():
        return
    
    # Configurar Git
    setup_git_config()
    
    # Inicializar repositório
    if not init_git_repo():
        print("❌ Falha ao inicializar repositório")
        return
    
    # Criar repositório no GitHub
    if not create_github_repo():
        print("❌ Falha ao criar repositório")
        return
    
    # Push para GitHub
    if not push_to_github():
        print("❌ Falha ao enviar arquivos")
        return
    
    # Configurar settings
    configure_repo_settings()
    
    # Sucesso!
    print("\n🎉 PROJETO PUBLICADO COM SUCESSO!")
    print("=" * 50)
    print("🌐 URL: https://github.com/toriotools/Torio-TTS-Simples")
    print("💰 Doações: https://ko-fi.com/toriotools")
    print("📋 Próximos passos:")
    print("   1. Verificar se README está formatado")
    print("   2. Testar botão de doação Ko-fi")
    print("   3. Promover o projeto nas redes sociais")
    print("   4. Monitorar stars e issues")

if __name__ == "__main__":
    main()