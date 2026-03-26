from django.shortcuts import render, redirect
from storage_app.models import AccessLog
from django.contrib.auth.decorators import login_required
from ml_app.generate_dataset import generate_dataset
from ml_app.detect import detect_anomaly
from auth_app.models import UserProfile
from django.contrib.auth import login
from django.contrib.auth.models import User
from django.http import HttpResponse
import pandas as pd

@login_required
def audit_logs(request):
    logs = AccessLog.objects.all().order_by('-timestamp')
    return render(request, 'audit_logs.html', {'logs': logs})

def anomaly_alerts(request):
    df = generate_dataset()

    # ✅ IF NO LOGS
    if df.empty:
        return render(request, 'alerts.html', {
            'alerts': [],
            'message': 'No activity logs available for anomaly detection.'
        })

    anomalies = detect_anomaly(df)

    return render(request, 'alerts.html', {
        'alerts': anomalies.to_dict(orient='records'),
        'message': None
    })

@login_required
def manage_users(request):
    # Only admin allowed
    if request.user.username != 'admin':
        return redirect('dashboard')

    users = UserProfile.objects.select_related('user').all()
    return render(request, 'manage_users.html', {'users': users})

@login_required
def toggle_user_status(request, user_id):
    if request.user.username != 'admin':
        return redirect('dashboard')

    profile = UserProfile.objects.get(id=user_id)
    profile.is_active = not profile.is_active
    profile.user.is_active = profile.is_active
    profile.user.save()
    profile.save()

    return redirect('manage_users')

def admin_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        # ✅ Hardcoded admin credentials
        if username == 'admin' and password == 'admin':

            # Create admin user if not exists
            user, created = User.objects.get_or_create(
                username='admin',
                defaults={
                    'is_staff': True,
                    'is_superuser': False
                }
            )

            # Set password if newly created
            if created:
                user.set_password('admin')
                user.save()

            login(request, user)
            return redirect('dashboard')

        else:
            return render(request, 'admin_login.html', {
                'error': 'Invalid Admin Credentials'
            })

    return render(request, 'admin_login.html')

def admin_logout(request):
    return redirect('admin_login')

from django.core.mail import send_mail

def anomaly_alerts(request):

    # Get logs from database
    logs = AccessLog.objects.all().values(
        'user_id',
        'action',
        'timestamp'
    )

    logs = list(logs)

    # If no logs available
    if len(logs) == 0:
        return render(request, 'anomaly_alerts.html', {
            'alerts': []
        })

    df = pd.DataFrame(logs)

    # Convert timestamp → hour
    df['hour'] = pd.to_datetime(df['timestamp']).dt.hour

    # Convert action → action_code
    action_map = {
        'login': 1,
        'upload': 2,
        'download': 3,
        'chat': 4
    }

    df['action_code'] = df['action'].map(action_map).fillna(0)

    # Detect anomalies
    alerts = detect_anomaly(df)

    # Send Email if anomaly exists
    if len(alerts) > 0:

        users = User.objects.all()

        for u in users:

            if u.email:

                send_mail(
                    subject='🚨 Healthcare Security Alert',

                    message="""
Security Alert Detected!

Suspicious activity found in Healthcare Cloud System.

Please login and verify activity.

Secure Healthcare Cloud System
""",

                    from_email='sanjaygeddati@gmail.com',
                    recipient_list=[u.email],
                    fail_silently=True
                )

    return render(request, 'anomaly_alerts.html', {
        'alerts': alerts
    })