from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),  # <-- This is the 'home' URL
    path('register/', views.register, name='register'),
    path('login/', views.login_user, name='login'),
    path('logout/', views.logout_user, name='logout'),
    path('profile/', views.profile, name='profile'),
]
