from django.urls import path
from .views import *

urlpatterns = [
    path('admin-panel/logs/', audit_logs, name='audit_logs'),
    path('admin-panel/manage-users/', manage_users, name='manage_users'),
    path('admin-panel/toggle-user/<int:user_id>/', toggle_user_status, name='toggle_user'),
    path('admin-panel/alerts/', anomaly_alerts, name='anomly_alerts'),
    path('admin-login/', admin_login, name='admin_login'),
    path('admin-logout/', admin_logout, name='admin_logout'),

]
