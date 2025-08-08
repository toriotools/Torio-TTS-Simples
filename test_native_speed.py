#!/usr/bin/env python3
"""
Teste do parâmetro NATIVO speed do modelo TTS
"""

from TTS.api import TTS
import os

def test_native_speed():
    print("🧪 Testando parâmetro NATIVO 'speed' do modelo TTS")
    print("=" * 50)
    
    # Carregar modelo
    tts = TTS(model_name="tts_models/es/css10/vits", progress_bar=False)
    
    # Texto de teste
    test_text = "Hola, este es un test del parámetro nativo de velocidad del modelo TTS."
    
    # Criar diretório
    os.makedirs("test_audio", exist_ok=True)
    
    # Testar diferentes velocidades NATIVAS
    speeds = [0.3, 0.5, 0.7, 1.0, 1.3]
    
    for speed in speeds:
        print(f"\n🎵 Gerando áudio com velocidade NATIVA {speed}...")
        output_file = f"test_audio/native_speed_{int(speed*100)}.wav"
        
        # Usar parâmetro NATIVO do modelo
        tts.tts_to_file(
            text=test_text,
            file_path=output_file,
            speed=speed  # Parâmetro NATIVO!
        )
        
        print(f"✅ Áudio gerado: {output_file}")
    
    print("\n🎉 Teste concluído!")
    print("🎧 Escute os arquivos para verificar a qualidade NATIVA:")
    print("   • native_speed_30.wav - 30% (muito lenta)")
    print("   • native_speed_50.wav - 50% (lenta)")
    print("   • native_speed_70.wav - 70% (moderada)")
    print("   • native_speed_100.wav - 100% (normal)")
    print("   • native_speed_130.wav - 130% (rápida)")
    print("\n💡 Qualidade deve ser PERFEITA com parâmetros nativos!")

if __name__ == "__main__":
    test_native_speed()