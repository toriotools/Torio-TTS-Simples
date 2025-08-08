#!/usr/bin/env python3
"""
Script para testar a qualidade da preservação do tom da voz
"""

from tts_processor import TTSProcessor
import os

def test_voice_quality():
    print("🧪 Testando qualidade da preservação do tom da voz")
    print("=" * 50)
    
    # Inicializar processador
    print("🔄 Carregando modelo TTS...")
    processor = TTSProcessor()
    print("✅ Modelo carregado")
    
    # Texto de teste
    test_text = "Hola, este es un test de calidad de voz. Vamos a probar diferentes velocidades para verificar que el tono se mantiene natural."
    
    # Criar diretório de teste
    os.makedirs("test_audio", exist_ok=True)
    
    # Gerar áudio original
    print("\n🎙️ Gerando áudio original (100% velocidade)...")
    original_file = "test_audio/original.wav"
    processor.tts.tts_to_file(text=test_text, file_path=original_file)
    print("✅ Áudio original gerado")
    
    # Testar diferentes velocidades
    speeds = [0.3, 0.5, 0.7, 0.8]
    
    for speed in speeds:
        print(f"\n🎵 Testando velocidade {int(speed*100)}%...")
        test_file = f"test_audio/speed_{int(speed*100)}.wav"
        
        # Copiar arquivo original
        import shutil
        shutil.copy2(original_file, test_file)
        
        # Ajustar velocidade
        processor.adjust_audio_speed(test_file, speed_factor=speed)
        print(f"✅ Áudio {int(speed*100)}% gerado: {test_file}")
    
    print("\n🎉 Teste concluído!")
    print("📁 Arquivos gerados em: test_audio/")
    print("🎧 Escute os arquivos para verificar a qualidade:")
    print("   • original.wav - Velocidade normal")
    print("   • speed_30.wav - 30% (muito lenta)")
    print("   • speed_50.wav - 50% (lenta)")
    print("   • speed_70.wav - 70% (pouco lenta)")
    print("   • speed_80.wav - 80% (quase normal)")
    print("\n💡 O tom da voz deve soar natural em todas as velocidades!")

if __name__ == "__main__":
    test_voice_quality()