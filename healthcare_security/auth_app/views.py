from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from .models import UserProfile
from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from storage_app.models import AccessLog
from storage_app.utils import get_client_ip
from django.contrib.auth import logout
from storage_app.models import Appointment

def register(request):

    if request.method == 'POST':

        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']
        role = request.POST['role']

        if User.objects.filter(username=username).exists():
            return HttpResponse("Username already exists")

        # Create User
        user = User.objects.create_user(
            username=username,
            password=password,
            email=email
        )

        # Create Profile
        UserProfile.objects.create(
            user=user,
            role=role
        )

        return redirect('/login/')

    return render(request, 'register.html')


def user_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(username=username, password=password)

        if user:
            if not user.is_active:
                return HttpResponse("Account Disabled by Admin")

            login(request, user)
            
            # ✅ LOG LOGIN ACTIVITY (Zero Trust)
            AccessLog.objects.create(
                user=user,
                action="LOGIN",
                ip_address=get_client_ip(request)
            )

            return redirect('dashboard')
        else:
            return HttpResponse("❌ Invalid Credentials")

    return render(request, 'login.html')

def admin_login(request):
    error = None

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        # HARD-CODED ADMIN CHECK
        if username == 'admin' and password == 'admin':

            # CREATE ADMIN USER IF NOT EXISTS
            user, created = User.objects.get_or_create(
                username='admin'
            )

            if created:
                user.set_password('admin')
                user.save()

            # LOGIN ADMIN
            login(request, user)

            # FORCE ADMIN ROLE
            profile, _ = UserProfile.objects.get_or_create(user=user)
            profile.role = 'ADMIN'
            profile.save()

            return redirect('dashboard')

        else:
            error = "Invalid admin credentials"

    return render(request, 'admin_login.html', {'error': error})


@login_required
def dashboard(request):

    # FETCH OR CREATE PROFILE (NO ROLE OVERRIDE)
    profile, _ = UserProfile.objects.get_or_create(
        user=request.user,
        defaults={'role': 'PATIENT'}
    )

    role = profile.role

    # ---------------- ADMIN ----------------
    if role == 'ADMIN':
        return render(request, 'admin_dashboard.html')

    # ---------------- DOCTOR ----------------
    elif role == 'DOCTOR':
        appointments = Appointment.objects.filter(
            doctor=request.user,
            status='CONFIRMED'
        ).select_related('patient')

        return render(request, 'doctor_dashboard.html', {
            'appointments': appointments
        })

    # ---------------- PATIENT ----------------
    elif role == 'PATIENT':
        confirmed_appointment = Appointment.objects.filter(
            patient=request.user,
            status='CONFIRMED'
        ).select_related('doctor').first()

        return render(request, 'patient_dashboard.html', {
            'confirmed_appointment': confirmed_appointment
        })

    return HttpResponse("Unauthorized role", status=403)


def landing(request):
    return render(request, 'landing.html')


@login_required
def user_logout(request):
    logout(request)
    return redirect('/')