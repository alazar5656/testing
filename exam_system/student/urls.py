from django.urls import path
from . import views

app_name = 'student'

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('exams/', views.available_exams, name='available_exams'),
    path('exams/<int:exam_id>/', views.exam_details, name='exam_details'),
    path('exams/<int:exam_id>/enroll/', views.enroll_exam, name='enroll_exam'),
    path('exams/<int:exam_id>/take/', views.take_exam, name='take_exam'),
    path('exams/<int:exam_id>/result/', views.exam_result, name='exam_result'),
    path('results/', views.my_results, name='my_results'),
    path('results/<int:result_id>/', views.result_detail, name='result_detail'),
    path('results/<int:result_id>/certificate/', views.download_certificate, name='download_certificate'),
    path('history/', views.exam_history, name='exam_history'),
]