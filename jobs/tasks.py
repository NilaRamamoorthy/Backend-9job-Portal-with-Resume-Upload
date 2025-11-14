from celery import shared_task
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from datetime import timedelta
from .models import Application

@shared_task
def send_interview_reminders():
    tomorrow = timezone.now().date() + timedelta(days=1)
    applications = Application.objects.filter(interview_date__date=tomorrow)
    
    for app in applications:
        applicant_email = app.applicant.user.email
        employer_email = app.job.employer.user.email
        job_title = app.job.title
        interview_date = app.interview_date.strftime("%Y-%m-%d %H:%M")
        
        subject = f"Interview Reminder: {job_title}"
        message = f"Hello,\n\nThis is a reminder for the interview for '{job_title}' scheduled on {interview_date}.\n\nBest regards,\nJobPortal"
        
        # Send email to applicant
        send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [applicant_email])
        # Send email to employer
        send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [employer_email])
