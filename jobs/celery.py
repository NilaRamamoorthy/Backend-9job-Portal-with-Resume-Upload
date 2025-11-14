import os
from celery import Celery
from celery.schedules import crontab

# Set default Django settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'jobportal.settings')

app = Celery('jobportal')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()

# Optional: Periodic task schedule
app.conf.beat_schedule = {
    'send-interview-reminders-daily': {
        'task': 'jobs.tasks.send_interview_reminders',
        'schedule': crontab(hour=8, minute=0),  # Every day at 8 AM
    },
}
