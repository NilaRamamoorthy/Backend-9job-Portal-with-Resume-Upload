from django.urls import path
from . import views

urlpatterns = [
    path('', views.job_list, name='job_list'),
    path('<int:id>/', views.job_detail, name='job_detail'),
    path('my-jobs/', views.my_applied_jobs, name='my_applied_jobs'),
    path('post/', views.post_job, name='post_job'),
    path('<int:id>/applicants/', views.view_applicants, name='view_applicants'),
    path('<int:job_id>/shortlist/<int:app_id>/', views.shortlist_applicant, name='shortlist_applicant'),
]
