from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import os
import uuid
from datetime import datetime
from database import Database
from config import CONFIG, print_config
from queue_manager import queue_manager

app = FastAPI(title="YouTube TTS Automation - TURBO MODE")
templates = Jinja2Templates(directory="templates")

# Criar diretórios
os.makedirs("static", exist_ok=True)
os.makedirs("templates", exist_ok=True)
os.makedirs("output", exist_ok=True)
os.makedirs("temp", exist_ok=True)

app.mount("/static", StaticFiles(directory="static"), name="static")

# Inicializar componentes
db = Database()

# O processamento agora é feito pelo queue_manager

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    jobs = db.get_all_jobs()
    return templates.TemplateResponse("index.html", {"request": request, "jobs": jobs})

@app.post("/generate")
async def generate_audio(
    script_name: str = Form(...),
    script_content: str = Form(...),
    speed_factor: float = Form(0.5)
):
    job_id = str(uuid.uuid4())
    
    # Salvar no banco
    db.create_job(job_id, script_name, script_content)
    
    # Adicionar à FILA REAL (não interrompe outros jobs)
    queue_position = queue_manager.add_job(job_id, script_name, script_content, speed_factor)
    
    return {
        "job_id": job_id, 
        "status": "queued", 
        "message": f"FILA REAL: Posição {queue_position} - {int(speed_factor*100)}% velocidade"
    }

@app.get("/status/{job_id}")
async def get_status(job_id: str):
    job = db.get_job(job_id)
    if not job:
        return {"error": "Job não encontrado"}
    return job

@app.get("/queue/status")
async def get_queue_status():
    """Retorna status da fila em tempo real"""
    return queue_manager.get_queue_status()

@app.post("/clear-history")
async def clear_history():
    """Limpa o histórico de jobs e arquivos de áudio"""
    try:
        # Limpar banco de dados (incluindo jobs órfãos PENDING)
        import sqlite3
        with sqlite3.connect(db.db_path) as conn:
            # Remover jobs concluídos, com erro E jobs órfãos (pending muito antigos)
            conn.execute("""
                DELETE FROM jobs 
                WHERE status IN ('completed', 'error') 
                OR (status = 'pending' AND datetime(created_at) < datetime('now', '-1 hour'))
                OR (status = 'queued' AND datetime(created_at) < datetime('now', '-1 hour'))
            """)
            conn.commit()
        
        # Limpar arquivos de áudio
        import glob
        output_files = glob.glob("output/*.wav")
        temp_files = glob.glob("temp/*/*.wav")
        deleted_count = 0
        
        # Remover arquivos de output
        for file in output_files:
            try:
                os.remove(file)
                deleted_count += 1
            except:
                pass
        
        # Remover arquivos temporários órfãos
        for file in temp_files:
            try:
                os.remove(file)
                deleted_count += 1
            except:
                pass
        
        # Remover diretórios temporários vazios
        import glob
        temp_dirs = glob.glob("temp/*")
        for temp_dir in temp_dirs:
            try:
                if os.path.isdir(temp_dir) and not os.listdir(temp_dir):
                    os.rmdir(temp_dir)
            except:
                pass
        
        return {
            "success": True,
            "message": f"Histórico limpo! {deleted_count} arquivos removidos.",
            "deleted_files": deleted_count
        }
        
    except Exception as e:
        return {
            "success": False,
            "message": f"Erro ao limpar histórico: {str(e)}"
        }

@app.post("/clean-orphans")
async def clean_orphan_jobs():
    """Limpa jobs órfãos (PENDING antigos) automaticamente"""
    try:
        import sqlite3
        with sqlite3.connect(db.db_path) as conn:
            # Remover jobs órfãos (pending/queued há mais de 30 minutos)
            cursor = conn.execute("""
                DELETE FROM jobs 
                WHERE (status IN ('pending', 'queued')) 
                AND datetime(created_at) < datetime('now', '-30 minutes')
            """)
            deleted_count = cursor.rowcount
            conn.commit()
        
        return {
            "success": True,
            "cleaned_jobs": deleted_count,
            "message": f"{deleted_count} jobs órfãos removidos"
        }
        
    except Exception as e:
        return {
            "success": False,
            "message": f"Erro ao limpar órfãos: {str(e)}"
        }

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
    print("⚡ MODO TURBO ATIVADO!")
    print_config()
    uvicorn.run(app, host=CONFIG['host'], port=CONFIG['port'])