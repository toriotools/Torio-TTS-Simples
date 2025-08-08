from celery import Celery
from config import CONFIG

# Configuração do Redis via config
REDIS_URL = CONFIG['redis_url']

# Criar instância do Celery
celery_app = Celery(
    'tts_automation',
    broker=REDIS_URL,
    backend=REDIS_URL,
    include=['tasks']
)

# Configurações do Celery
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='America/Sao_Paulo',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,  # 30 minutos timeout
    task_soft_time_limit=25 * 60,  # 25 minutos soft timeout
    worker_prefetch_multiplier=1,  # Processar uma task por vez
    task_acks_late=True,
    worker_disable_rate_limits=False,
    task_default_queue='tts_queue',
    task_routes={
        'tasks.process_tts_script': {'queue': 'tts_queue'},
    }
)

if __name__ == '__main__':
    celery_app.start()