from django.urls import path
from . import views

app_name = 'exams'

urlpatterns = [
    path('', views.exam_list, name='list'),
    path('<int:exam_id>/', views.exam_detail, name='detail'),
    path('create/', views.create_exam, name='create'),
    path('<int:exam_id>/edit/', views.edit_exam, name='edit'),
]