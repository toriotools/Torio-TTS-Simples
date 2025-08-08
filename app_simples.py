from fastapi import FastAPI, Form, Request, BackgroundTasks
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import os
import uuid
from datetime import datetime
from tts_processor import TTSProcessor
from database import Database

app = FastAPI(title="YouTube TTS Automation - Versão Simples")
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

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    jobs = db.get_all_jobs()
    return templates.TemplateResponse("index.html", {"request": request, "jobs": jobs})

@app.post("/generate")
async def generate_audio(
    background_tasks: BackgroundTasks,
    script_name: str = Form(...),
    script_content: str = Form(...)
):
    # Criar job único
    job_id = str(uuid.uuid4())
    
    # Salvar no banco
    db.create_job(job_id, script_name, script_content)
    
    # Processar em background (SEM Celery)
    background_tasks.add_task(tts_processor.process_script, job_id, script_name, script_content)
    
    return {"job_id": job_id, "status": "processing", "message": "Processamento iniciado"}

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
    print("🚀 Iniciando versão SIMPLES (sem Redis)")
    print("📋 Acesse: http://127.0.0.1:9000")
    uvicorn.run(app, host="127.0.0.1", port=9000)