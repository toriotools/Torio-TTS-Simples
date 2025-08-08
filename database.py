import sqlite3
import json
from datetime import datetime
from typing import Dict, List, Optional

class Database:
    def __init__(self, db_path: str = "tts_jobs.db"):
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        """Inicializa o banco de dados"""
        with sqlite3.connect(self.db_path) as conn:
            # Criar tabela se não existir
            conn.execute("""
                CREATE TABLE IF NOT EXISTS jobs (
                    id TEXT PRIMARY KEY,
                    script_name TEXT NOT NULL,
                    script_content TEXT NOT NULL,
                    status TEXT DEFAULT 'pending',
                    message TEXT DEFAULT '',
                    task_id TEXT DEFAULT '',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Verificar se coluna task_id existe, se não, adicionar
            cursor = conn.execute("PRAGMA table_info(jobs)")
            columns = [column[1] for column in cursor.fetchall()]
            
            if 'task_id' not in columns:
                print("🔧 Atualizando estrutura do banco de dados...")
                conn.execute("ALTER TABLE jobs ADD COLUMN task_id TEXT DEFAULT ''")
                print("✅ Banco de dados atualizado")
            
            conn.commit()
    
    def create_job(self, job_id: str, script_name: str, script_content: str) -> bool:
        """Cria um novo job"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("""
                    INSERT INTO jobs (id, script_name, script_content, status, message)
                    VALUES (?, ?, ?, 'pending', 'Na fila de processamento')
                """, (job_id, script_name, script_content))
                conn.commit()
            return True
        except Exception as e:
            print(f"Erro ao criar job: {e}")
            return False
    
    def get_job(self, job_id: str) -> Optional[Dict]:
        """Busca um job específico"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.execute("""
                    SELECT * FROM jobs WHERE id = ?
                """, (job_id,))
                row = cursor.fetchone()
                
                if row:
                    return dict(row)
                return None
        except Exception as e:
            print(f"Erro ao buscar job: {e}")
            return None
    
    def get_all_jobs(self) -> List[Dict]:
        """Busca todos os jobs ordenados por data"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.execute("""
                    SELECT id, script_name, status, message, created_at, updated_at
                    FROM jobs 
                    ORDER BY created_at DESC
                """)
                rows = cursor.fetchall()
                
                return [dict(row) for row in rows]
        except Exception as e:
            print(f"Erro ao buscar jobs: {e}")
            return []
    
    def update_job_status(self, job_id: str, status: str, message: str = "") -> bool:
        """Atualiza o status de um job"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("""
                    UPDATE jobs 
                    SET status = ?, message = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (status, message, job_id))
                conn.commit()
            return True
        except Exception as e:
            print(f"Erro ao atualizar job: {e}")
            return False
    
    def update_job_task_id(self, job_id: str, task_id: str) -> bool:
        """Atualiza o task_id do Celery para um job"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("""
                    UPDATE jobs 
                    SET task_id = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (task_id, job_id))
                conn.commit()
            return True
        except Exception as e:
            print(f"Erro ao atualizar task_id: {e}")
            return False
    
    def delete_job(self, job_id: str) -> bool:
        """Remove um job do banco"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("DELETE FROM jobs WHERE id = ?", (job_id,))
                conn.commit()
            return True
        except Exception as e:
            print(f"Erro ao deletar job: {e}")
            return False