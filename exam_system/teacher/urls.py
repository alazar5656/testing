from django.urls import path
from . import views

app_name = 'teacher'

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('exams/', views.my_exams, name='my_exams'),
    path('exams/create/', views.create_exam, name='create_exam'),
    path('exams/quick/', views.quick_exam, name='quick_exam'),
    path('exams/<int:exam_id>/', views.exam_detail, name='exam_detail'),
    path('exams/<int:exam_id>/edit/', views.edit_exam, name='edit_exam'),
    path('exams/<int:exam_id>/questions/', views.manage_questions, name='manage_questions'),
    path('exams/<int:exam_id>/results/', views.exam_results, name='exam_results'),
    path('results/', views.results, name='results'),
    path('analytics/', views.analytics, name='analytics'),
    path('question-bank/', views.question_bank, name='question_bank'),
]