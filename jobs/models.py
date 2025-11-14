from django.db import models
from accounts.models import UserProfile

class Job(models.Model):
    employer = models.ForeignKey(
        UserProfile, 
        on_delete=models.CASCADE,
        limit_choices_to={'role': 'employer'}
    )
    title = models.CharField(max_length=100)
    description = models.TextField()
    location = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    last_date = models.DateField()

    def __str__(self):
        return self.title


class Resume(models.Model):
    user = models.ForeignKey(
        UserProfile, 
        on_delete=models.CASCADE,
        limit_choices_to={'role': 'job_seeker'}
    )
    file = models.FileField(upload_to='resumes/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.user.username}'s Resume"


class Application(models.Model):
    STATUS_CHOICES = (
        ('applied', 'Applied'),
        ('shortlisted', 'Shortlisted'),
        ('rejected', 'Rejected'),
    )
    job = models.ForeignKey(Job, on_delete=models.CASCADE)
    applicant = models.ForeignKey(
        UserProfile,
        on_delete=models.CASCADE,
        limit_choices_to={'role': 'job_seeker'}
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='applied')
    interview_date = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return f"{self.applicant.user.username} -> {self.job.title}"
