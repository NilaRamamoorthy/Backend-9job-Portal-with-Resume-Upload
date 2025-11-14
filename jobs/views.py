from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from accounts.models import UserProfile
from .models import Job, Application, Resume
from .forms import JobPostForm
from datetime import datetime

# ---------------- Job List ----------------
@login_required
def job_list(request):
    profile = request.user.userprofile
    if profile.role == 'employer':
        # Employers see only their posted jobs
        jobs = Job.objects.filter(employer=profile)
        return render(request, 'jobs/job_list.html', {
            'jobs': jobs,
            'is_employer': True
        })
    else:
        # Job seekers see all jobs
        jobs = Job.objects.all()
        # IDs of jobs the user has applied for
        applied_job_ids = Application.objects.filter(applicant=profile).values_list('job_id', flat=True)
        return render(request, 'jobs/job_list.html', {
            'jobs': jobs,
            'is_employer': False,
            'applied_job_ids': applied_job_ids
        })



# ---------------- Job Detail & Apply ----------------
@login_required
def job_detail(request, id):
    job = get_object_or_404(Job, id=id)
    profile = request.user.userprofile

    # Job seeker applies
    if request.method == 'POST' and profile.role == 'job_seeker':
        if Application.objects.filter(job=job, applicant=profile).exists():
            messages.warning(request, 'You have already applied for this job.')
        else:
            # Handle resume upload
            resume_file = request.FILES.get('resume')
            if not resume_file:
                messages.error(request, 'Please upload a resume to apply.')
                return redirect('job_detail', id=id)
            
            # Save resume
            resume = Resume.objects.create(user=profile, file=resume_file)
            
            # Create application
            Application.objects.create(job=job, applicant=profile)
            
            messages.success(request, 'Applied successfully.')
            return redirect('job_detail', id=id)

    # For showing applied status
    applied_job_ids = Application.objects.filter(applicant=profile).values_list('job_id', flat=True)
    return render(request, 'jobs/job_detail.html', {'job': job, 'applied_job_ids': applied_job_ids})



# ---------------- Post Job (Employer) ----------------
@login_required
def post_job(request):
    profile = request.user.userprofile
    if profile.role != 'employer':
        messages.error(request, 'Only employers can post jobs.')
        return redirect('job_list')

    if request.method == 'POST':
        form = JobPostForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.employer = profile
            job.save()
            messages.success(request, 'Job posted successfully.')
            return redirect('job_list')
    else:
        form = JobPostForm()
    return render(request, 'jobs/post_job.html', {'form': form})


# ---------------- View Applicants (Employer) ----------------
@login_required
def view_applicants(request, id):
    profile = request.user.userprofile
    if profile.role != 'employer':
        messages.error(request, 'Only employers can view applicants.')
        return redirect('job_list')

    job = get_object_or_404(Job, id=id, employer=profile)

    # Filtering by status
    status_filter = request.GET.get('status')
    if status_filter:
        applications = Application.objects.filter(job=job, status=status_filter)
    else:
        applications = Application.objects.filter(job=job)

    return render(request, 'jobs/applicants.html', {'applications': applications, 'job': job})



# ---------------- Shortlist / Schedule Interview ----------------
@login_required
def shortlist_applicant(request, job_id, app_id):
    profile = request.user.userprofile
    if profile.role != 'employer':
        messages.error(request, 'Only employers can update applications.')
        return redirect('job_list')

    application = get_object_or_404(Application, id=app_id, job__id=job_id, job__employer=profile)

    if request.method == 'POST':
        status = request.POST.get('status')
        interview_date_str = request.POST.get('interview_date')
        application.status = status

        if interview_date_str:
            # Convert string to datetime
            try:
                interview_date = datetime.fromisoformat(interview_date_str)
                application.interview_date = interview_date
            except ValueError:
                messages.error(request, 'Invalid date format.')
                return redirect('shortlist_applicant', job_id=job_id, app_id=app_id)

            # Send email to applicant
            send_mail(
                subject=f'Interview Scheduled: {application.job.title}',
                message=(
                    f'Hello {application.applicant.user.username},\n\n'
                    f'Your interview for "{application.job.title}" is scheduled on {interview_date.strftime("%Y-%m-%d %H:%M")}.\n\n'
                    'Best regards,\nJobPortal Team'
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[application.applicant.user.email],
            )

        application.save()
        messages.success(request, 'Application updated successfully. Email sent if interview was scheduled.')
        return redirect('view_applicants', id=job_id)

    return render(request, 'jobs/shortlist.html', {'application': application})


@login_required
def my_applied_jobs(request):
    profile = request.user.userprofile
    if profile.role != 'job_seeker':
        messages.error(request, 'Only job seekers can access this page.')
        return redirect('job_list')

    applications = Application.objects.filter(applicant=profile)
    return render(request, 'jobs/my_jobs.html', {'applications': applications})
