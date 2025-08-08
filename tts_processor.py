import os
import re
import torch
from TTS.api import TTS
from pydub import AudioSegment
from database import Database

# Fix para PyTorch 2.6 - permitir carregamento de modelos TTS
torch.serialization.add_safe_globals([
    'TTS.utils.radam.RAdam',
    'TTS.tts.layers.glow_tts.monotonic_align.maximum_path_c',
    'TTS.tts.utils.text.symbols',
    'TTS.utils.audio.AudioProcessor'
])

class TTSProcessor:
    def __init__(self):
        # Inicializar TTS com modelo em espanhol
        try:
            print("🔄 Carregando modelo TTS...")
            
            # Tentar diferentes modelos em ordem de preferência
            models_to_try = [
                "tts_models/es/css10/vits",
                "tts_models/multilingual/multi-dataset/xtts_v2", 
                "tts_models/es/mai/tacotron2-DDC"
            ]
            
            self.tts = None
            for model_name in models_to_try:
                try:
                    print(f"🔄 Tentando modelo: {model_name}")
                    self.tts = TTS(model_name=model_name, progress_bar=False)
                    print(f"✅ Modelo {model_name} carregado com sucesso!")
                    break
                except Exception as model_error:
                    print(f"❌ Erro com {model_name}: {model_error}")
                    continue
            
            if not self.tts:
                raise Exception("Nenhum modelo TTS funcionou. Execute: python setup.py")
                
        except Exception as e:
            print(f"❌ Erro ao carregar modelo TTS: {e}")
            print("💡 Execute primeiro: python setup.py")
            raise e
        
        self.db = Database()
        
    def split_text(self, text, max_chars=800):
        """Divide o texto em blocos MAIORES para acelerar processamento"""
        # Limpar texto
        text = re.sub(r'\s+', ' ', text.strip())
        
        # Se texto é pequeno, não dividir
        if len(text) <= max_chars:
            return [text]
        
        # Dividir por parágrafos primeiro
        paragraphs = text.split('\n\n')
        chunks = []
        
        for paragraph in paragraphs:
            if len(paragraph) <= max_chars:
                chunks.append(paragraph)
            else:
                # Dividir por frases, mas em blocos maiores
                sentences = re.split(r'[.!?]+', paragraph)
                current_chunk = ""
                
                for sentence in sentences:
                    sentence = sentence.strip()
                    if not sentence:
                        continue
                        
                    if len(current_chunk + sentence) <= max_chars:
                        current_chunk += sentence + ". "
                    else:
                        if current_chunk:
                            chunks.append(current_chunk.strip())
                        current_chunk = sentence + ". "
                
                if current_chunk:
                    chunks.append(current_chunk.strip())
        
        return [chunk for chunk in chunks if chunk.strip()]
    
    def process_script(self, job_id: str, script_name: str, script_content: str):
        """Processa o roteiro completo"""
        try:
            # Atualizar status
            self.db.update_job_status(job_id, "processing", "Dividindo texto...")
            
            # Dividir texto em blocos
            chunks = self.split_text(script_content)
            total_chunks = len(chunks)
            
            self.db.update_job_status(job_id, "processing", f"Processando {total_chunks} blocos...")
            
            # Gerar áudio para cada bloco
            audio_files = []
            temp_dir = f"temp/{job_id}"
            os.makedirs(temp_dir, exist_ok=True)
            
            for i, chunk in enumerate(chunks):
                chunk_file = f"{temp_dir}/chunk_{i:03d}.wav"
                
                # Gerar áudio
                self.tts.tts_to_file(text=chunk, file_path=chunk_file)
                
                # Ajustar velocidade usando pydub (mais lenta)
                self.adjust_audio_speed(chunk_file, speed_factor=0.5)
                audio_files.append(chunk_file)
                
                # Atualizar progresso
                progress = f"Processando bloco {i+1}/{total_chunks}"
                self.db.update_job_status(job_id, "processing", progress)
            
            # Juntar todos os áudios
            self.db.update_job_status(job_id, "processing", "Juntando áudios...")
            self.merge_audio_files(audio_files, f"output/{job_id}.wav")
            
            # Limpar arquivos temporários
            for file in audio_files:
                if os.path.exists(file):
                    os.remove(file)
            os.rmdir(temp_dir)
            
            # Finalizar
            self.db.update_job_status(job_id, "completed", "Áudio gerado com sucesso!")
            
        except Exception as e:
            self.db.update_job_status(job_id, "error", f"Erro: {str(e)}")
    
    def adjust_audio_speed(self, audio_file, speed_factor=0.8):
        """Ajusta velocidade SEM alterar o tom - Preserva qualidade da voz"""
        if speed_factor == 1.0:
            return  # Não fazer nada se velocidade normal
            
        try:
            print(f"🎵 Ajustando velocidade para {speed_factor} (preservando tom)")
            
            # Método 1: Tentar usar pyrubberband (melhor qualidade)
            if self._adjust_speed_rubberband(audio_file, speed_factor):
                return
            
            # Método 2: Fallback para librosa (boa qualidade)
            if self._adjust_speed_librosa(audio_file, speed_factor):
                return
            
            # Método 3: Fallback para pydub (qualidade básica)
            self._adjust_speed_pydub_safe(audio_file, speed_factor)
            
        except Exception as e:
            print(f"⚠️ Erro ao ajustar velocidade: {e}")
            # Se falhar, manter áudio original
    
    def _adjust_speed_rubberband(self, audio_file, speed_factor):
        """Método 1: Rubber Band - Melhor qualidade, preserva tom perfeitamente"""
        try:
            import pyrubberband as pyrb
            import soundfile as sf
            
            # Carregar áudio
            data, sample_rate = sf.read(audio_file)
            
            # Ajustar velocidade preservando pitch
            stretched = pyrb.time_stretch(data, sample_rate, 1.0 / speed_factor)
            
            # Salvar resultado
            sf.write(audio_file, stretched, sample_rate)
            print("✅ Velocidade ajustada com Rubber Band (qualidade máxima)")
            return True
            
        except ImportError:
            print("⚠️ pyrubberband não disponível, tentando librosa...")
            return False
        except Exception as e:
            print(f"⚠️ Erro com pyrubberband: {e}")
            return False
    
    def _adjust_speed_librosa(self, audio_file, speed_factor):
        """Método 2: Librosa - Boa qualidade, preserva tom"""
        try:
            import librosa
            import soundfile as sf
            
            # Carregar áudio
            y, sr = librosa.load(audio_file, sr=None)
            
            # Ajustar velocidade preservando pitch usando phase vocoder
            y_stretched = librosa.effects.time_stretch(y, rate=speed_factor)
            
            # Salvar resultado
            sf.write(audio_file, y_stretched, sr)
            print("✅ Velocidade ajustada com Librosa (boa qualidade)")
            return True
            
        except ImportError:
            print("⚠️ librosa não disponível, usando pydub...")
            return False
        except Exception as e:
            print(f"⚠️ Erro com librosa: {e}")
            return False
    
    def _adjust_speed_pydub_safe(self, audio_file, speed_factor):
        """Método 3: PyDub melhorado - Preserva tom melhor que antes"""
        try:
            from pydub import AudioSegment
            
            audio = AudioSegment.from_wav(audio_file)
            
            # Método melhorado que preserva mais o tom
            if speed_factor < 1.0:
                # Para tornar mais lento, usar método que preserva melhor o pitch
                # Duplicar samples e depois ajustar frame rate
                playback_speed = 1.0 / speed_factor
                
                # Método que preserva melhor o tom
                slower_audio = audio._spawn(
                    audio.raw_data,
                    overrides={
                        "frame_rate": int(audio.frame_rate / playback_speed)
                    }
                ).set_frame_rate(audio.frame_rate)
                
            else:
                # Para acelerar
                slower_audio = audio.speedup(playback_speed=speed_factor)
            
            # Exportar
            slower_audio.export(audio_file, format="wav")
            print("✅ Velocidade ajustada com PyDub (qualidade básica)")
            
        except Exception as e:
            print(f"⚠️ Erro com pydub: {e}")
            # Manter áudio original se tudo falhar
    
    def merge_audio_files(self, audio_files, output_path):
        """Junta múltiplos arquivos de áudio - VERSÃO OTIMIZADA"""
        if len(audio_files) == 1:
            # Se só tem um arquivo, só copiar
            import shutil
            shutil.copy2(audio_files[0], output_path)
            return
            
        combined = AudioSegment.empty()
        
        for audio_file in audio_files:
            if os.path.exists(audio_file):
                audio = AudioSegment.from_wav(audio_file)
                # Pausa menor para acelerar
                combined += audio + AudioSegment.silent(duration=500)  # 500ms
        
        # Exportar mais rápido - mono e compressão
        combined.export(output_path, format="wav", parameters=["-ac", "1", "-ar", "22050"])