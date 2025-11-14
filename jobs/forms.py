from django import forms
from .models import Job

class JobPostForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = ['title', 'description', 'location', 'last_date']
        widgets = {
            'last_date': forms.DateInput(attrs={'type': 'date'}),
        }
