from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse

from .models import SecureRecord, AccessLog, Appointment, Prescription, ClinicalNote
from .utils import get_client_ip

from crypto_app.aes import encrypt_data, decrypt_data
from crypto_app.hash import generate_hash, verify_hash
from django.contrib.auth.models import User
from .models import ChatMessage
from django.db.models import Q
from auth_app.models import UserProfile

# ---------------------------------------
# SECURE FILE UPLOAD
# ---------------------------------------
@login_required
def upload_record(request):
    if request.method == 'POST':
        uploaded_file = request.FILES['file']
        doctor_id = request.POST.get('doctor_id')
        doctor = User.objects.get(id=doctor_id)

        file_data = uploaded_file.read().decode('utf-8')
        secret_key = "dynamic_secure_key"

        encrypted = encrypt_data(file_data, secret_key)
        hash_val = generate_hash(encrypted)

        SecureRecord.objects.create(
            user=request.user,
            doctor=doctor,
            filename=uploaded_file.name,
            encrypted_data=encrypted,
            hash_value=hash_val
        )

        return render(request, 'upload_success.html')

    doctors = User.objects.filter(userprofile__role='DOCTOR')
    return render(request, 'upload.html', {'doctors': doctors})

# ---------------------------------------
# SECURE FILE DOWNLOAD
# ---------------------------------------
@login_required
def download_record(request, record_id):
    record = SecureRecord.objects.get(id=record_id)
    profile = UserProfile.objects.get(user=request.user)

    # PATIENT: own record
    if profile.role == 'PATIENT' and record.user == request.user:
        allowed = True

    # DOCTOR: ONLY assigned doctor
    elif profile.role == 'DOCTOR' and record.doctor == request.user:
        allowed = True

    # ADMIN (optional)
    elif profile.role == 'ADMIN':
        allowed = True

    else:
        allowed = False

    if not allowed:
        return HttpResponse("Unauthorized access")

    if not verify_hash(record.encrypted_data, record.hash_value):
        return HttpResponse("Data integrity compromised")

    decrypted = decrypt_data(record.encrypted_data, "dynamic_secure_key")

    response = HttpResponse(decrypted, content_type='text/plain')
    response['Content-Disposition'] = f'attachment; filename="{record.filename}"'
    return response



@login_required
def book_appointment(request):
    doctors = User.objects.filter(userprofile__role='DOCTOR')

    if request.method == 'POST':
        doctor_id = request.POST['doctor']
        date = request.POST['date']
        time = request.POST['time']

        Appointment.objects.create(
            patient=request.user,
            doctor_id=doctor_id,
            date=date,
            time=time
        )

        return redirect('dashboard')

    return render(request, 'book_appointment.html', {'doctors': doctors})

@login_required
def confirm_appointment(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)

    if appointment.doctor != request.user:
        return HttpResponse("Unauthorized")

    appointment.status = 'CONFIRMED'
    appointment.save()
    return redirect('/doctor/appointments/')


@login_required
def reject_appointment(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)

    if appointment.doctor != request.user:
        return HttpResponse("Unauthorized")

    appointment.status = 'REJECTED'
    appointment.save()
    return redirect('/doctor/appointments/')

@login_required
def patient_history(request):
    appointments = Appointment.objects.filter(patient=request.user)
    return render(request, 'patient_history.html', {'appointments': appointments})

@login_required
def doctor_appointments(request):
    appointments = Appointment.objects.filter(doctor=request.user)
    return render(request, 'doctor_appointments.html', {'appointments': appointments})


@login_required
def add_prescription(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)

    if appointment.doctor != request.user or appointment.status != 'CONFIRMED':
        return HttpResponse("Prescription allowed only after confirmation")

    if request.method == 'POST':
        text = request.POST['prescription']
        Prescription.objects.create(
            appointment=appointment,
            doctor=request.user,
            patient=appointment.patient,
            text=text
        )
        return redirect('/doctor/appointments/')

    return render(request, 'add_prescription.html', {'appointment': appointment})


@login_required
def add_clinical_note(request, appointment_id):
    appointment = Appointment.objects.get(id=appointment_id)

    if request.method == 'POST':
        ClinicalNote.objects.create(
            appointment=appointment,
            doctor=request.user,
            note=request.POST['note']
        )
        return redirect('doctor_appointments')

    return render(request, 'clinical_note.html', {'appointment': appointment})


@login_required
def chat_view(request, user_id):
    other_user = get_object_or_404(User, id=user_id)

    # ---------------- SECURITY CHECK ----------------
    # Chat allowed only if a CONFIRMED appointment exists
    if request.user.userprofile.role == 'PATIENT':
        allowed = Appointment.objects.filter(
            patient=request.user,
            doctor=other_user,
            status='CONFIRMED'
        ).exists()

    elif request.user.userprofile.role == 'DOCTOR':
        allowed = Appointment.objects.filter(
            doctor=request.user,
            patient=other_user,
            status='CONFIRMED'
        ).exists()
    else:
        return HttpResponse("Unauthorized", status=403)

    if not allowed:
        return HttpResponse(
            "Chat is allowed only after appointment confirmation.",
            status=403
        )

    # ---------------- FETCH CHAT MESSAGES ----------------
    messages = ChatMessage.objects.filter(
        Q(sender=request.user, receiver=other_user) |
        Q(sender=other_user, receiver=request.user)
    ).order_by('timestamp')

    # ---------------- SEND MESSAGE ----------------
    if request.method == 'POST':
        msg = request.POST.get('message', '').strip()

        if msg:
            ChatMessage.objects.create(
                sender=request.user,
                receiver=other_user,
                message=msg
            )

        return redirect('chat', user_id=other_user.id)

    # ---------------- RENDER CHAT ----------------
    return render(request, 'chat.html', {
        'messages': messages,
        'other_user': other_user
    })


@login_required
def doctor_patient_records(request):
    records = SecureRecord.objects.filter(doctor=request.user)
    return render(request, 'doctor_patient_records.html', {'records': records})

@login_required
def cancel_appointment(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)

    # Only patient who booked it can cancel
    if appointment.patient != request.user:
        return HttpResponse("Unauthorized", status=403)

    # Only pending or confirmed can be cancelled
    if appointment.status in ['PENDING', 'CONFIRMED']:
        appointment.status = 'CANCELLED'
        appointment.save()

    return redirect('patient_history')

