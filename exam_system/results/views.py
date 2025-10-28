from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponse
from .models import ExamResult, ExamAttempt

@login_required
def result_list(request):
    """Results list view"""
    results = ExamResult.objects.all().select_related('attempt__exam', 'attempt__student')
    return render(request, 'results/list.html', {'results': results})

@login_required
def result_detail(request, result_id):
    """Result detail view"""
    result = get_object_or_404(ExamResult, id=result_id)
    return render(request, 'results/detail.html', {'result': result})

@login_required
def export_results(request):
    """Export results view"""
    return HttpResponse("Export functionality placeholder")

@login_required
def analytics(request):
    """Analytics view"""
    return render(request, 'results/analytics.html')