from django.urls import path
from . import views

app_name = 'results'

urlpatterns = [
    path('', views.result_list, name='list'),
    path('<int:result_id>/', views.result_detail, name='detail'),
    path('export/', views.export_results, name='export'),
    path('analytics/', views.analytics, name='analytics'),
]