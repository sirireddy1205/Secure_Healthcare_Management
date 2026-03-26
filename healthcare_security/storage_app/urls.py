from django.urls import path
from .views import *

urlpatterns = [
    path('upload/', upload_record, name='upload'),
    path('download/<int:record_id>/', download_record, name='download'),
    path('book-appointment/', book_appointment, name='book_appointment'),
    path('history/', patient_history, name='patient_history'),
    path('doctor/appointments/', doctor_appointments, name='doctor_appointments'),
    path('prescription/<int:appointment_id>/', add_prescription, name='add_prescription'),
    path('clinical-note/<int:appointment_id>/', add_clinical_note, name='add_clinical_note'),
    path('chat/<int:user_id>/', chat_view, name='chat'),
    path('doctor/patient-records/', doctor_patient_records, name='doctor_patient_records'),
    path('confirm-appointment/<int:appointment_id>/', confirm_appointment),
    path('reject-appointment/<int:appointment_id>/', reject_appointment),\
    path('cancel-appointment/<int:appointment_id>/', cancel_appointment, name='cancel_appointment'),
]
