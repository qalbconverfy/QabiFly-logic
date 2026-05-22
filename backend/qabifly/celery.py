import os
from celery import Celery

# Set default Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'qabifly.settings')

app = Celery('qabifly')

# Load configuration from Django settings, with namespace 'CELERY'
app.config_from_object('django.conf:settings', namespace='CELERY')

# Auto-discover tasks from all registered Django app configs
app.autodiscover_tasks()


@app.task(bind=True)
def debug_task(self):
    """Test task for debugging Celery configuration."""
    print(f'Request: {self.request!r}')
