from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.utils import timezone
from django.db.models import Count, Avg
from exams.models import Exam, Subject, Question
from results.models import ExamAttempt, ExamResult

@login_required
def dashboard(request):
    """Teacher dashboard view"""
    if request.user.user_type != 'teacher':
        messages.error(request, 'Access denied. Teachers only.')
        return redirect('home')
    
    # Get teacher statistics
    created_exams = Exam.objects.filter(teacher=request.user)
    total_attempts = ExamAttempt.objects.filter(exam__teacher=request.user, status='completed')
    
    stats = {
        'total_exams': created_exams.count(),
        'active_exams': created_exams.filter(is_active=True).count(),
        'total_students': total_attempts.values('student').distinct().count(),
        'avg_pass_rate': (total_attempts.filter(is_passed=True).count() / max(total_attempts.count(), 1)) * 100
    }
    
    # Recent exams
    recent_exams = created_exams.select_related('subject').order_by('-created_at')[:5]
    
    # Pending tasks (example)
    pending_tasks = [
        {
            'icon': 'edit',
            'color': 'warning',
            'description': 'Exams pending questions',
            'count': created_exams.filter(questions__isnull=True).count()
        },
        {
            'icon': 'check',
            'color': 'info',
            'description': 'Results to review',
            'count': ExamResult.objects.filter(attempt__exam__teacher=request.user, is_published=False).count()
        }
    ]
    
    # Recent activities
    recent_activities = []
    for exam in recent_exams:
        recent_activities.append({
            'icon': 'plus',
            'color': 'primary',
            'title': 'Exam Created',
            'description': f'Created exam: {exam.title}',
            'timestamp': exam.created_at
        })
    
    context = {
        'stats': stats,
        'recent_exams': recent_exams,
        'pending_tasks': pending_tasks,
        'recent_activities': recent_activities,
        'current_date': timezone.now()
    }
    
    return render(request, 'teacher/dashboard.html', context)

@login_required
def my_exams(request):
    """My exams view"""
    if request.user.user_type != 'teacher':
        messages.error(request, 'Access denied. Teachers only.')
        return redirect('home')
    
    exams = Exam.objects.filter(teacher=request.user).select_related('subject').order_by('-created_at')
    
    context = {
        'exams': exams
    }
    
    return render(request, 'teacher/my_exams.html', context)

@login_required
def create_exam(request):
    """Create exam view"""
    if request.user.user_type != 'teacher':
        messages.error(request, 'Access denied. Teachers only.')
        return redirect('home')
    
    if request.method == 'POST':
        # Handle form submission
        messages.success(request, 'Exam created successfully!')
        return redirect('teacher:my_exams')
    
    return render(request, 'teacher/create_exam.html')

# Placeholder views
@login_required
def quick_exam(request):
    return render(request, 'teacher/quick_exam.html')

@login_required
def exam_detail(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id, teacher=request.user)
    return render(request, 'teacher/exam_detail.html', {'exam': exam})

@login_required
def edit_exam(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id, teacher=request.user)
    return render(request, 'teacher/edit_exam.html', {'exam': exam})

@login_required
def manage_questions(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id, teacher=request.user)
    return render(request, 'teacher/manage_questions.html', {'exam': exam})

@login_required
def exam_results(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id, teacher=request.user)
    return render(request, 'teacher/exam_results.html', {'exam': exam})

@login_required
def results(request):
    return render(request, 'teacher/results.html')

@login_required
def analytics(request):
    return render(request, 'teacher/analytics.html')

@login_required
def question_bank(request):
    return render(request, 'teacher/question_bank.html')