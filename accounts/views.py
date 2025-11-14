from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from .forms import UserRegisterForm, ResumeUploadForm
from .models import UserProfile
from jobs.models import Resume


from django.shortcuts import render

def home(request):
    return render(request, 'accounts/home.html')

# ---------------- Registration ----------------
from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import UserRegisterForm
from django.contrib.auth import login

def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, 'Account created successfully!')
            login(request, user)
            return redirect('job_list')  # redirect after login
    else:
        form = UserRegisterForm()
    
    return render(request, 'accounts/register.html', {'user_form': form})


# ---------------- Login ----------------
from django.contrib.auth.forms import AuthenticationForm

def login_user(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                # Redirect based on role
                if user.userprofile.role == 'employer':
                    return redirect('job_list')  # Employer sees their jobs
                else:
                    return redirect('job_list')  # Job seeker sees all jobs
            else:
                messages.error(request, 'Invalid username or password')
    else:
        form = AuthenticationForm()
    return render(request, 'accounts/login.html', {'form': form})


# ---------------- Logout ----------------
def logout_user(request):
    logout(request)
    return redirect('login')

# ---------------- Profile & Resume Upload ----------------
from django.contrib.auth.decorators import login_required

@login_required
def profile(request):
    profile = request.user.userprofile
    resumes = Resume.objects.filter(user=profile)

    if request.method == 'POST' and profile.role == 'job_seeker':
        form = ResumeUploadForm(request.POST, request.FILES)
        if form.is_valid():
            resume = form.save(commit=False)
            resume.user = profile
            resume.save()
            messages.success(request, 'Resume uploaded successfully.')
            return redirect('profile')
    else:
        form = ResumeUploadForm()

    context = {
        'profile': profile,
        'resumes': resumes,
        'form': form
    }
    return render(request, 'accounts/profile.html', context)
