from fastapi import FastAPI, Form, Request, BackgroundTasks
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import os
import uuid
from datetime import datetime
from database import Database
from tts_processor import TTSProcessor
from config import CONFIG, print_config

app = FastAPI(title="YouTube TTS Automation")
templates = Jinja2Templates(directory="templates")

# Criar diretórios necessários
os.makedirs("static", exist_ok=True)
os.makedirs("templates", exist_ok=True)
os.makedirs("output", exist_ok=True)
os.makedirs("temp", exist_ok=True)

app.mount("/static", StaticFiles(directory="static"), name="static")

# Inicializar componentes
db = Database()
tts_processor = TTSProcessor()

def process_script_with_speed(job_id: str, script_name: str, script_content: str, speed_factor: float):
    """Processa o roteiro com velocidade personalizada"""
    try:
        print(f"🚀 Iniciando processamento do job {job_id}")
        
        # Atualizar status
        db.update_job_status(job_id, "processing", "Inicializando processamento...")
        
        # Dividir texto em blocos
        db.update_job_status(job_id, "processing", "Dividindo texto...")
        chunks = tts_processor.split_text(script_content)
        total_chunks = len(chunks)
        
        print(f"📝 Job {job_id}: {total_chunks} blocos para processar")
        db.update_job_status(job_id, "processing", f"Processando {total_chunks} blocos...")
        
        # Gerar áudio para cada bloco
        audio_files = []
        temp_dir = f"temp/{job_id}"
        os.makedirs(temp_dir, exist_ok=True)
        
        for i, chunk in enumerate(chunks):
            chunk_file = f"{temp_dir}/chunk_{i:03d}.wav"
            
            # Atualizar progresso detalhado
            progress_msg = f"Processando bloco {i+1}/{total_chunks}"
            db.update_job_status(job_id, "processing", progress_msg)
            print(f"🎙️ Job {job_id}: {progress_msg}")
            
            # Gerar áudio
            tts_processor.tts.tts_to_file(text=chunk, file_path=chunk_file)
            
            # Ajustar velocidade conforme selecionado pelo usuário
            tts_processor.adjust_audio_speed(chunk_file, speed_factor=speed_factor)
            
            audio_files.append(chunk_file)
        
        # Juntar todos os áudios
        print(f"🔗 Job {job_id}: Juntando áudios...")
        db.update_job_status(job_id, "processing", "Juntando áudios...")
        tts_processor.merge_audio_files(audio_files, f"output/{job_id}.wav")
        
        # Limpar arquivos temporários
        for file in audio_files:
            if os.path.exists(file):
                os.remove(file)
        if os.path.exists(temp_dir):
            os.rmdir(temp_dir)
        
        # Finalizar
        print(f"✅ Job {job_id}: Concluído com sucesso!")
        db.update_job_status(job_id, "completed", "Áudio gerado com sucesso!")
        
    except Exception as e:
        error_msg = f"Erro: {str(e)}"
        print(f"❌ Job {job_id}: {error_msg}")
        db.update_job_status(job_id, "error", error_msg)

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    jobs = db.get_all_jobs()
    return templates.TemplateResponse("index.html", {"request": request, "jobs": jobs})

@app.post("/generate")
async def generate_audio(
    background_tasks: BackgroundTasks,
    script_name: str = Form(...),
    script_content: str = Form(...),
    speed_factor: float = Form(0.5)
):
    # Criar job único
    job_id = str(uuid.uuid4())
    
    # Salvar no banco
    db.create_job(job_id, script_name, script_content)
    
    # Processar em background (versão simples sem Celery)
    background_tasks.add_task(process_script_with_speed, job_id, script_name, script_content, speed_factor)
    
    return {
        "job_id": job_id, 
        "status": "queued", 
        "message": f"Adicionado à fila (velocidade: {int(speed_factor*100)}%)"
    }

@app.get("/status/{job_id}")
async def get_status(job_id: str):
    job = db.get_job(job_id)
    if not job:
        return {"error": "Job não encontrado"}
    return job

@app.get("/download/{job_id}")
async def download_audio(job_id: str):
    job = db.get_job(job_id)
    if not job or job["status"] != "completed":
        return {"error": "Áudio não disponível"}
    
    file_path = f"output/{job_id}.wav"
    if os.path.exists(file_path):
        return FileResponse(file_path, filename=f"{job['script_name']}.wav")
    return {"error": "Arquivo não encontrado"}

if __name__ == "__main__":
    import uvicorn
    print_config()
    print("🚀 Iniciando servidor TTS...")
    uvicorn.run(app, host=CONFIG['host'], port=CONFIG['port'])