from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.utils import timezone
from django.core.paginator import Paginator
from .models import Exam, Subject, Question, Choice, ExamEnrollment
from .forms import ExamForm, QuestionForm, ExamSearchForm

def exam_list(request):
    """Public exam list view"""
    form = ExamSearchForm(request.GET)
    exams = Exam.objects.filter(is_active=True).select_related('subject', 'teacher')
    
    if form.is_valid():
        if form.cleaned_data['search_query']:
            exams = exams.filter(title__icontains=form.cleaned_data['search_query'])
        if form.cleaned_data['subject']:
            exams = exams.filter(subject=form.cleaned_data['subject'])
        if form.cleaned_data['difficulty']:
            exams = exams.filter(difficulty=form.cleaned_data['difficulty'])
    
    paginator = Paginator(exams, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'exams': page_obj,
        'form': form,
        'subjects': Subject.objects.all(),
        'is_paginated': page_obj.has_other_pages(),
        'page_obj': page_obj
    }
    
    return render(request, 'exams/list.html', context)

def exam_detail(request, exam_id):
    """Public exam detail view"""
    exam = get_object_or_404(Exam, id=exam_id, is_active=True)
    
    context = {
        'exam': exam,
        'questions_count': exam.questions.count(),
        'is_enrolled': False
    }
    
    if request.user.is_authenticated:
        context['is_enrolled'] = ExamEnrollment.objects.filter(
            student=request.user,
            exam=exam,
            is_active=True
        ).exists()
    
    return render(request, 'exams/detail.html', context)

# Basic placeholder views for other functionality
@login_required
def create_exam(request):
    """Create exam view (placeholder)"""
    return render(request, 'exams/create.html')

@login_required 
def edit_exam(request, exam_id):
    """Edit exam view (placeholder)"""
    exam = get_object_or_404(Exam, id=exam_id)
    return render(request, 'exams/edit.html', {'exam': exam})
