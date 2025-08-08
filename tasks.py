from celery_app import celery_app
from tts_processor import TTSProcessor
from database import Database
import traceback

# Instância global do processador TTS (carregado uma vez)
tts_processor = None
db = Database()

def get_tts_processor():
    """Lazy loading do processador TTS"""
    global tts_processor
    if tts_processor is None:
        print("🔄 Inicializando TTS Processor no worker...")
        tts_processor = TTSProcessor()
        print("✅ TTS Processor inicializado")
    return tts_processor

@celery_app.task(bind=True, name='tasks.process_tts_script')
def process_tts_script(self, job_id: str, script_name: str, script_content: str, speed_factor: float = 0.5):
    """Task do Celery para processar roteiro TTS"""
    try:
        print(f"🚀 Iniciando processamento do job {job_id}")
        
        # Atualizar status para processando
        db.update_job_status(job_id, "processing", "Inicializando processamento...")
        
        # Obter processador TTS
        processor = get_tts_processor()
        
        # Atualizar progresso
        self.update_state(
            state='PROGRESS',
            meta={'current': 0, 'total': 100, 'status': 'Dividindo texto...'}
        )
        
        # Dividir texto em blocos
        chunks = processor.split_text(script_content)
        total_chunks = len(chunks)
        
        db.update_job_status(job_id, "processing", f"Processando {total_chunks} blocos...")
        
        # Gerar áudio para cada bloco
        audio_files = []
        temp_dir = f"temp/{job_id}"
        import os
        os.makedirs(temp_dir, exist_ok=True)
        
        for i, chunk in enumerate(chunks):
            chunk_file = f"{temp_dir}/chunk_{i:03d}.wav"
            
            # Atualizar progresso
            progress = int((i / total_chunks) * 80)  # 80% para geração
            self.update_state(
                state='PROGRESS',
                meta={
                    'current': progress, 
                    'total': 100, 
                    'status': f'Gerando áudio {i+1}/{total_chunks}'
                }
            )
            
            # Gerar áudio
            processor.tts.tts_to_file(text=chunk, file_path=chunk_file)
            
            # Ajustar velocidade conforme selecionado pelo usuário
            processor.adjust_audio_speed(chunk_file, speed_factor=speed_factor)
            
            audio_files.append(chunk_file)
            
            # Atualizar status no banco
            progress_msg = f"Processando bloco {i+1}/{total_chunks}"
            db.update_job_status(job_id, "processing", progress_msg)
        
        # Juntar todos os áudios
        self.update_state(
            state='PROGRESS',
            meta={'current': 90, 'total': 100, 'status': 'Juntando áudios...'}
        )
        
        db.update_job_status(job_id, "processing", "Juntando áudios...")
        processor.merge_audio_files(audio_files, f"output/{job_id}.wav")
        
        # Limpar arquivos temporários
        for file in audio_files:
            if os.path.exists(file):
                os.remove(file)
        os.rmdir(temp_dir)
        
        # Finalizar
        db.update_job_status(job_id, "completed", "Áudio gerado com sucesso!")
        
        return {
            'current': 100, 
            'total': 100, 
            'status': 'Concluído!',
            'result': f'Áudio gerado: output/{job_id}.wav'
        }
        
    except Exception as e:
        error_msg = f"Erro: {str(e)}"
        print(f"❌ Erro no job {job_id}: {error_msg}")
        print(traceback.format_exc())
        
        db.update_job_status(job_id, "error", error_msg)
        
        self.update_state(
            state='FAILURE',
            meta={'current': 0, 'total': 100, 'status': error_msg}
        )
        
        raise self.retry(exc=e, countdown=60, max_retries=3)