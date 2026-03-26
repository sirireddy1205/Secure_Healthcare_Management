from django.urls import path
from .views import *

urlpatterns = [
    path('register/', register, name='register'),
    path('login/', user_login, name='login'),
    path('dashboard/', dashboard, name='dashboard'),
    path('', landing, name='landing'),
    path('logout/', user_logout, name='logout'),
    path('admin-login/', admin_login, name='admin_login'),
]
