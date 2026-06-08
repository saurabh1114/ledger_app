import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ledger_project.settings.dev')

app = Celery('ledger_project')

# Reads CELERY_* keys from Django settings
app.config_from_object('django.conf:settings', namespace='CELERY')

# Auto-discovers tasks.py in every INSTALLED_APP
app.autodiscover_tasks()
# Also discover tasks defined in views.py
app.autodiscover_tasks(['users'], related_name='views')
