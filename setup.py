"""
Script de configuração inicial do sistema TTS
Baixa o modelo e configura o ambiente
"""

import os
import sys
import torch
from TTS.api import TTS

# Fix para PyTorch 2.6 - permitir carregamento de modelos TTS
torch.serialization.add_safe_globals([
    'TTS.utils.radam.RAdam',
    'TTS.tts.layers.glow_tts.monotonic_align.maximum_path_c',
    'TTS.tts.utils.text.symbols',
    'TTS.utils.audio.AudioProcessor'
])

def setup_tts_model():
    """Baixa e configura o modelo TTS em espanhol"""
    print("🔄 Configurando modelo TTS em espanhol...")
    
    try:
        # Criar diretórios necessários
        os.makedirs("models", exist_ok=True)
        os.makedirs("output", exist_ok=True)
        os.makedirs("temp", exist_ok=True)
        
        print("📁 Diretórios criados")
        
        # Baixar modelo TTS - usando modelo mais compatível
        print("⬇️ Baixando modelo TTS (pode demorar alguns minutos)...")
        
        # Tentar diferentes modelos em ordem de preferência
        models_to_try = [
            "tts_models/es/css10/vits",
            "tts_models/multilingual/multi-dataset/xtts_v2",
            "tts_models/es/mai/tacotron2-DDC"
        ]
        
        tts = None
        for model_name in models_to_try:
            try:
                print(f"🔄 Tentando modelo: {model_name}")
                tts = TTS(model_name=model_name, progress_bar=True)
                print(f"✅ Modelo {model_name} carregado com sucesso!")
                break
            except Exception as e:
                print(f"❌ Erro com {model_name}: {e}")
                continue
        
        if not tts:
            raise Exception("Nenhum modelo TTS funcionou")
        
        # Teste rápido
        print("🧪 Testando modelo...")
        test_file = "temp/test.wav"
        tts.tts_to_file(text="Hola, este es un test del sistema TTS.", file_path=test_file)
        
        if os.path.exists(test_file):
            print("✅ Modelo configurado com sucesso!")
            os.remove(test_file)  # Limpar arquivo de teste
            return True
        else:
            print("❌ Erro no teste do modelo")
            return False
            
    except Exception as e:
        print(f"❌ Erro ao configurar modelo: {e}")
        return False

def check_ffmpeg():
    """Verifica se FFmpeg está instalado"""
    print("🔍 Verificando FFmpeg...")
    
    try:
        import subprocess
        result = subprocess.run(['ffmpeg', '-version'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ FFmpeg encontrado")
            return True
        else:
            print("❌ FFmpeg não encontrado")
            return False
    except FileNotFoundError:
        print("❌ FFmpeg não instalado")
        print("📋 Instale FFmpeg:")
        print("   Windows: https://ffmpeg.org/download.html")
        print("   Linux: sudo apt install ffmpeg")
        print("   Mac: brew install ffmpeg")
        return False

def main():
    print("🚀 Configuração inicial do YouTube TTS Automation")
    print("=" * 50)
    
    # Verificar FFmpeg
    if not check_ffmpeg():
        print("\n⚠️ Instale FFmpeg antes de continuar")
        return False
    
    # Configurar modelo TTS
    if not setup_tts_model():
        print("\n❌ Falha na configuração do modelo")
        return False
    
    print("\n🎉 Sistema configurado com sucesso!")
    print("📋 Para executar:")
    print("   python app.py")
    print("   Acesse: http://localhost:8000")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)