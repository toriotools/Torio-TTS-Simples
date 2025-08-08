#!/usr/bin/env python3
"""
Gerenciador de Fila Real para processamento sequencial de jobs TTS
"""

import threading
import queue
import time
from typing import Dict, Any
from database import Database

class TTSQueueManager:
    def __init__(self):
        self.job_queue = queue.Queue()
        self.current_job = None
        self.is_processing = False
        self.worker_thread = None
        self.db = Database()
        self.should_stop = False
        
        # Iniciar worker thread
        self.start_worker()
    
    def start_worker(self):
        """Inicia a thread worker que processa a fila"""
        if self.worker_thread is None or not self.worker_thread.is_alive():
            self.worker_thread = threading.Thread(target=self._worker_loop, daemon=True)
            self.worker_thread.start()
            print("✅ Worker da fila iniciado")
    
    def add_job(self, job_id: str, script_name: str, script_content: str, speed_factor: float):
        """Adiciona um job à fila"""
        job_data = {
            'job_id': job_id,
            'script_name': script_name,
            'script_content': script_content,
            'speed_factor': speed_factor,
            'added_at': time.time()
        }
        
        self.job_queue.put(job_data)
        
        # Atualizar status no banco
        queue_position = self.job_queue.qsize()
        if queue_position == 1 and not self.is_processing:
            self.db.update_job_status(job_id, "queued", "Próximo na fila...")
        else:
            self.db.update_job_status(job_id, "queued", f"Posição na fila: {queue_position}")
        
        print(f"📋 Job {job_id} adicionado à fila (posição: {queue_position})")
        return queue_position
    
    def _worker_loop(self):
        """Loop principal do worker que processa jobs sequencialmente"""
        print("🔄 Worker da fila iniciado - processando jobs sequencialmente")
        
        while not self.should_stop:
            try:
                # Aguardar próximo job (timeout de 1 segundo)
                job_data = self.job_queue.get(timeout=1.0)
                
                # Marcar como processando
                self.current_job = job_data
                self.is_processing = True
                
                # Processar job
                self._process_job(job_data)
                
                # Marcar como concluído
                self.job_queue.task_done()
                self.current_job = None
                self.is_processing = False
                
            except queue.Empty:
                # Timeout - continuar loop
                continue
            except Exception as e:
                print(f"❌ Erro no worker: {e}")
                if self.current_job:
                    self.db.update_job_status(
                        self.current_job['job_id'], 
                        "error", 
                        f"Erro no worker: {str(e)}"
                    )
                self.current_job = None
                self.is_processing = False
    
    def _process_job(self, job_data: Dict[str, Any]):
        """Processa um job individual"""
        job_id = job_data['job_id']
        script_name = job_data['script_name']
        script_content = job_data['script_content']
        speed_factor = job_data['speed_factor']
        
        try:
            print(f"🚀 Processando job {job_id} (fila real)")
            
            # Importar aqui para evitar import circular
            from tts_processor import TTSProcessor
            
            # Obter processador (cache global)
            if not hasattr(self, '_tts_processor'):
                print("🔄 Carregando modelo TTS (primeira vez)...")
                self._tts_processor = TTSProcessor()
                print("✅ Modelo TTS carregado e em cache!")
            
            processor = self._tts_processor
            
            # Atualizar status
            self.db.update_job_status(job_id, "processing", "Iniciando processamento...")
            
            # Dividir texto
            chunks = processor.split_text(script_content, max_chars=1000)
            total_chunks = len(chunks)
            
            print(f"📝 Job {job_id}: {total_chunks} blocos para processar")
            self.db.update_job_status(job_id, "processing", f"Processando {total_chunks} blocos...")
            
            # Processamento direto para textos pequenos
            if len(script_content) <= 1000:
                print(f"⚡ Job {job_id}: Processamento direto (texto pequeno)")
                self.db.update_job_status(job_id, "processing", "Processamento direto...")
                
                output_file = f"output/{job_id}.wav"
                processor.tts.tts_to_file(
                    text=script_content,
                    file_path=output_file,
                    speed=speed_factor
                )
                
                print(f"✅ Job {job_id}: Concluído (direto)")
                self.db.update_job_status(job_id, "completed", "Áudio gerado com sucesso!")
                return
            
            # Processamento em blocos para textos maiores
            import os
            audio_files = []
            temp_dir = f"temp/{job_id}"
            os.makedirs(temp_dir, exist_ok=True)
            
            for i, chunk in enumerate(chunks):
                chunk_file = f"{temp_dir}/chunk_{i:03d}.wav"
                
                # Atualizar progresso
                progress_msg = f"Processando bloco {i+1}/{total_chunks}"
                self.db.update_job_status(job_id, "processing", progress_msg)
                print(f"🎙️ Job {job_id}: {progress_msg}")
                
                # Gerar áudio com parâmetro nativo
                processor.tts.tts_to_file(
                    text=chunk,
                    file_path=chunk_file,
                    speed=speed_factor
                )
                
                audio_files.append(chunk_file)
            
            # Juntar áudios
            print(f"🔗 Job {job_id}: Juntando {len(audio_files)} áudios...")
            self.db.update_job_status(job_id, "processing", "Finalizando...")
            processor.merge_audio_files(audio_files, f"output/{job_id}.wav")
            
            # Limpar temporários
            for file in audio_files:
                if os.path.exists(file):
                    os.remove(file)
            if os.path.exists(temp_dir):
                os.rmdir(temp_dir)
            
            print(f"✅ Job {job_id}: Concluído com sucesso!")
            self.db.update_job_status(job_id, "completed", "Áudio gerado com sucesso!")
            
        except Exception as e:
            error_msg = f"Erro: {str(e)}"
            print(f"❌ Job {job_id}: {error_msg}")
            self.db.update_job_status(job_id, "error", error_msg)
    
    def get_queue_status(self):
        """Retorna status da fila"""
        return {
            'queue_size': self.job_queue.qsize(),
            'is_processing': self.is_processing,
            'current_job': self.current_job['job_id'] if self.current_job else None
        }
    
    def stop(self):
        """Para o worker"""
        self.should_stop = True
        if self.worker_thread:
            self.worker_thread.join(timeout=5.0)

# Instância global do gerenciador de fila
queue_manager = TTSQueueManager()