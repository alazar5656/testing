from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.utils import timezone
from django.core.paginator import Paginator
from django.db.models import Avg, Count, Max
from django.db import models
from exams.models import Exam, Subject, ExamEnrollment
from results.models import ExamAttempt, ExamResult

@login_required
def dashboard(request):
    """Student dashboard view"""
    if request.user.user_type != 'student':
        messages.error(request, 'Access denied. Students only.')
        return redirect('home')
    
    # Get student statistics
    attempts = ExamAttempt.objects.filter(student=request.user, status='completed')
    stats = {
        'total_exams': attempts.count(),
        'completed_exams': attempts.count(),
        'average_score': attempts.aggregate(avg=Avg('percentage'))['avg'] or 0,
        'rank': None  # Would need complex calculation
    }
    
    # Get upcoming exams
    enrolled_exams = ExamEnrollment.objects.filter(
        student=request.user, 
        is_active=True
    ).values_list('exam_id', flat=True)
    
    upcoming_exams = Exam.objects.filter(
        id__in=enrolled_exams,
        is_active=True,
        start_time__gte=timezone.now()
    ).order_by('start_time')[:5]
    
    # Get recent results
    recent_results = ExamResult.objects.filter(
        attempt__student=request.user
    ).select_related('attempt__exam').order_by('-created_at')[:5]
    
    context = {
        'stats': stats,
        'upcoming_exams': upcoming_exams,
        'recent_results': recent_results,
        'current_date': timezone.now()
    }
    
    return render(request, 'student/dashboard.html', context)

@login_required
def available_exams(request):
    """Available exams view"""
    if request.user.user_type != 'student':
        messages.error(request, 'Access denied. Students only.')
        return redirect('home')
    
    exams = Exam.objects.filter(is_active=True).select_related('subject', 'teacher')
    
    # Get enrolled exam IDs
    enrolled_exam_ids = ExamEnrollment.objects.filter(
        student=request.user,
        is_active=True
    ).values_list('exam_id', flat=True)
    
    # Filtering
    search = request.GET.get('search', '')
    subject = request.GET.get('subject', '')
    difficulty = request.GET.get('difficulty', '')
    
    if search:
        exams = exams.filter(title__icontains=search)
    if subject:
        exams = exams.filter(subject_id=subject)
    if difficulty:
        exams = exams.filter(difficulty=difficulty)
    
    paginator = Paginator(exams, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'exams': page_obj,
        'enrolled_exam_ids': list(enrolled_exam_ids),
        'subjects': Subject.objects.all(),
        'is_paginated': page_obj.has_other_pages(),
        'page_obj': page_obj
    }
    
    return render(request, 'student/available_exams.html', context)

@login_required
def exam_details(request, exam_id):
    """Exam details view"""
    exam = get_object_or_404(Exam, id=exam_id, is_active=True)
    
    is_enrolled = ExamEnrollment.objects.filter(
        student=request.user,
        exam=exam,
        is_active=True
    ).exists()
    
    context = {
        'exam': exam,
        'is_enrolled': is_enrolled,
        'questions_count': exam.questions.count()
    }
    
    return render(request, 'student/exam_details.html', context)

@login_required
def enroll_exam(request, exam_id):
    """Enroll in exam"""
    if request.method == 'POST':
        exam = get_object_or_404(Exam, id=exam_id, is_active=True)
        
        enrollment, created = ExamEnrollment.objects.get_or_create(
            student=request.user,
            exam=exam,
            defaults={'is_active': True}
        )
        
        if created:
            messages.success(request, f'Successfully enrolled in {exam.title}!')
        else:
            messages.info(request, f'You are already enrolled in {exam.title}.')
    
    return redirect('student:available_exams')

@login_required
def take_exam(request, exam_id):
    """Take exam view"""
    exam = get_object_or_404(Exam, id=exam_id, is_active=True)
    
    # Check if student is enrolled
    if not ExamEnrollment.objects.filter(student=request.user, exam=exam, is_active=True).exists():
        messages.error(request, 'You must be enrolled to take this exam.')
        return redirect('student:available_exams')
    
    # Check if exam is available
    if not exam.is_available():
        messages.error(request, 'This exam is not currently available.')
        return redirect('student:available_exams')
    
    # Handle exam submission
    if request.method == 'POST':
        # Process exam submission
        messages.success(request, 'Exam submitted successfully!')
        return redirect('student:my_results')
    
    # Get questions
    questions = exam.questions.all().prefetch_related('choices')
    
    # Calculate time left
    time_left = exam.duration_minutes  # Simplified
    
    context = {
        'exam': exam,
        'questions': questions,
        'time_left': time_left
    }
    
    return render(request, 'student/take_exam.html', context)

@login_required
def my_results(request):
    """My results view"""
    if request.user.user_type != 'student':
        messages.error(request, 'Access denied. Students only.')
        return redirect('home')
    
    results = ExamResult.objects.filter(
        attempt__student=request.user
    ).select_related('attempt__exam__subject').order_by('-created_at')
    
    # Statistics
    attempts = ExamAttempt.objects.filter(student=request.user, status='completed')
    stats = {
        'total_exams': attempts.count(),
        'passed_exams': attempts.filter(is_passed=True).count(),
        'average_score': attempts.aggregate(avg=Avg('percentage'))['avg'] or 0,
        'highest_score': attempts.aggregate(max=Max('percentage'))['max'] or 0
    }
    
    paginator = Paginator(results, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'results': page_obj,
        'stats': stats,
        'subjects': Subject.objects.all(),
        'is_paginated': page_obj.has_other_pages(),
        'page_obj': page_obj
    }
    
    return render(request, 'student/my_results.html', context)

# Placeholder views
@login_required
def exam_result(request, exam_id):
    return render(request, 'student/exam_result.html')

@login_required
def result_detail(request, result_id):
    return render(request, 'student/result_detail.html')

@login_required
def download_certificate(request, result_id):
    return HttpResponse("Certificate download placeholder")

@login_required
def exam_history(request):
    return render(request, 'student/exam_history.html')