#!/usr/bin/env python3
"""
Script para verificar os parâmetros suportados pelo modelo TTS
"""

from TTS.api import TTS
import inspect

def check_tts_parameters():
    print("🔍 Verificando parâmetros do modelo TTS...")
    print("=" * 50)
    
    # Carregar modelo
    tts = TTS(model_name="tts_models/es/css10/vits", progress_bar=False)
    
    # Verificar parâmetros da função tts_to_file
    print("📋 Parâmetros da função tts_to_file:")
    sig = inspect.signature(tts.tts_to_file)
    for param_name, param in sig.parameters.items():
        default = param.default if param.default != inspect.Parameter.empty else "Obrigatório"
        print(f"   • {param_name}: {param.annotation if param.annotation != inspect.Parameter.empty else 'Any'} = {default}")
    
    print("\n📋 Parâmetros da função tts:")
    sig2 = inspect.signature(tts.tts)
    for param_name, param in sig2.parameters.items():
        default = param.default if param.default != inspect.Parameter.empty else "Obrigatório"
        print(f"   • {param_name}: {param.annotation if param.annotation != inspect.Parameter.empty else 'Any'} = {default}")
    
    # Verificar se modelo suporta speaker_wav ou outros parâmetros
    print(f"\n🔍 Tipo do modelo: {type(tts.synthesizer.tts_model)}")
    print(f"🔍 Nome do modelo: {tts.synthesizer.tts_config.model}")
    
    # Testar parâmetros disponíveis
    print("\n🧪 Testando parâmetros disponíveis...")
    
    test_text = "Hola, este es un test."
    
    # Teste 1: Parâmetro speed
    try:
        audio = tts.tts(text=test_text, speed=0.5)
        print("✅ Parâmetro 'speed' suportado!")
    except Exception as e:
        print(f"❌ Parâmetro 'speed' não suportado: {e}")
    
    # Teste 2: Parâmetro length_scale (comum em VITS)
    try:
        audio = tts.tts(text=test_text, length_scale=2.0)  # 2.0 = mais lento
        print("✅ Parâmetro 'length_scale' suportado!")
    except Exception as e:
        print(f"❌ Parâmetro 'length_scale' não suportado: {e}")
    
    # Teste 3: Parâmetro duration_scale
    try:
        audio = tts.tts(text=test_text, duration_scale=2.0)
        print("✅ Parâmetro 'duration_scale' suportado!")
    except Exception as e:
        print(f"❌ Parâmetro 'duration_scale' não suportado: {e}")
    
    # Teste 4: Verificar se há configurações no modelo
    print(f"\n📋 Configurações do modelo:")
    if hasattr(tts.synthesizer.tts_config, '__dict__'):
        for key, value in tts.synthesizer.tts_config.__dict__.items():
            if 'speed' in key.lower() or 'length' in key.lower() or 'duration' in key.lower():
                print(f"   • {key}: {value}")

if __name__ == "__main__":
    check_tts_parameters()