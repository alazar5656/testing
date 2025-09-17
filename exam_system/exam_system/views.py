from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Avg
from django.utils import timezone
from accounts.models import User
from exams.models import Exam, Subject
from results.models import ExamAttempt, ExamResult

def home(request):
    """Home page view with platform overview and statistics"""
    context = {}
    
    # Get platform statistics
    stats = {
        'total_users': User.objects.count(),
        'total_exams': Exam.objects.count(),
        'total_attempts': ExamAttempt.objects.count(),
        'active_exams': Exam.objects.filter(
            is_active=True,
            start_time__lte=timezone.now(),
            end_time__gte=timezone.now()
        ).count()
    }
    context['stats'] = stats
    
    # Get recent exams for display
    recent_exams = Exam.objects.filter(
        is_active=True
    ).order_by('-created_at')[:6]
    context['recent_exams'] = recent_exams
    
    return render(request, 'home.html', context)

def about(request):
    """About page view"""
    return render(request, 'about.html')

def contact(request):
    """Contact page view"""
    if request.method == 'POST':
        # Handle contact form submission
        # In a real application, you would save this to database or send email
        return render(request, 'contact.html', {'success': True})
    
    return render(request, 'contact.html')

def faq(request):
    """FAQ page view"""
    return render(request, 'faq.html')

def help_center(request):
    """Help center view"""
    return render(request, 'help.html')

def privacy_policy(request):
    """Privacy policy view"""
    return render(request, 'privacy_policy.html')

def terms_of_service(request):
    """Terms of service view"""
    return render(request, 'terms_of_service.html')

@login_required
def profile_redirect(request):
    """Redirect users to appropriate dashboard based on user type"""
    if request.user.user_type == 'student':
        return redirect('student:dashboard')
    elif request.user.user_type == 'teacher':
        return redirect('teacher:dashboard')
    else:
        return redirect('admin:index')