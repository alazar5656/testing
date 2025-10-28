from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction, models
from django.http import JsonResponse
from django.utils import timezone
from .forms import CustomUserCreationForm, CustomAuthenticationForm, UserProfileForm, StudentProfileForm, TeacherProfileForm, PasswordChangeForm
from .models import User, StudentProfile, TeacherProfile
from results.models import ExamAttempt, ExamResult
from exams.models import Exam

def register(request):
    """User registration view"""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                user = form.save()
                
                # Create profile based on user type
                if user.user_type == 'student':
                    StudentProfile.objects.create(
                        user=user,
                        student_id=f"STU{user.id:06d}"
                    )
                elif user.user_type == 'teacher':
                    TeacherProfile.objects.create(
                        user=user,
                        employee_id=f"TCH{user.id:06d}"
                    )
                
                # Log the user in
                username = form.cleaned_data.get('username')
                raw_password = form.cleaned_data.get('password1')
                user = authenticate(username=username, password=raw_password)
                login(request, user)
                
                messages.success(request, f'Welcome {user.get_full_name()}! Your account has been created successfully.')
                
                # Redirect based on user type
                if user.user_type == 'student':
                    return redirect('student:dashboard')
                elif user.user_type == 'teacher':
                    return redirect('teacher:dashboard')
                else:
                    return redirect('home')
    else:
        form = CustomUserCreationForm()
        # Pre-select user type if provided in URL
        user_type = request.GET.get('type')
        if user_type in ['student', 'teacher']:
            form.fields['user_type'].initial = user_type
    
    return render(request, 'accounts/register.html', {'form': form})

def user_login(request):
    """User login view"""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {user.get_full_name()}!')
                
                # Redirect to next URL or dashboard
                next_url = request.GET.get('next')
                if next_url:
                    return redirect(next_url)
                
                # Redirect based on user type
                if user.user_type == 'student':
                    return redirect('student:dashboard')
                elif user.user_type == 'teacher':
                    return redirect('teacher:dashboard')
                else:
                    return redirect('admin:index')
    else:
        form = CustomAuthenticationForm()
    
    return render(request, 'accounts/login.html', {'form': form})

@login_required
def user_logout(request):
    """User logout view"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('home')

@login_required
def profile(request):
    """User profile view"""
    context = {
        'user': request.user,
        'current_date': timezone.now()
    }
    
    # Get user-specific statistics
    if request.user.user_type == 'student':
        attempts = ExamAttempt.objects.filter(student=request.user, status='completed')
        context['student_stats'] = {
            'total_exams': attempts.count(),
            'passed_exams': attempts.filter(is_passed=True).count(),
            'average_score': attempts.aggregate(avg=models.Avg('percentage'))['avg'] or 0,
            'current_rank': None  # This would require more complex calculation
        }
        
        # Recent activities
        context['recent_activities'] = []
        for attempt in attempts.order_by('-created_at')[:5]:
            context['recent_activities'].append({
                'icon': 'file-alt',
                'color': 'success' if attempt.is_passed else 'danger',
                'description': f'Completed {attempt.exam.title}',
                'timestamp': attempt.created_at
            })
    
    elif request.user.user_type == 'teacher':
        created_exams = Exam.objects.filter(teacher=request.user)
        total_attempts = ExamAttempt.objects.filter(exam__teacher=request.user, status='completed')
        
        context['teacher_stats'] = {
            'total_exams': created_exams.count(),
            'total_students': total_attempts.values('student').distinct().count(),
            'active_exams': created_exams.filter(is_active=True).count(),
            'avg_pass_rate': total_attempts.filter(is_passed=True).count() / max(total_attempts.count(), 1) * 100
        }
        
        # Recent activities
        context['recent_activities'] = []
        for exam in created_exams.order_by('-created_at')[:5]:
            context['recent_activities'].append({
                'icon': 'plus',
                'color': 'primary',
                'description': f'Created exam: {exam.title}',
                'timestamp': exam.created_at
            })
    
    return render(request, 'accounts/profile.html', context)

@login_required
def edit_profile(request):
    """Edit user profile view"""
    if request.method == 'POST':
        user_form = UserProfileForm(request.POST, request.FILES, instance=request.user)
        
        profile_form = None
        if request.user.user_type == 'student' and hasattr(request.user, 'student_profile'):
            profile_form = StudentProfileForm(request.POST, instance=request.user.student_profile)
        elif request.user.user_type == 'teacher' and hasattr(request.user, 'teacher_profile'):
            profile_form = TeacherProfileForm(request.POST, instance=request.user.teacher_profile)
        
        if user_form.is_valid() and (profile_form is None or profile_form.is_valid()):
            user_form.save()
            if profile_form:
                profile_form.save()
            
            messages.success(request, 'Your profile has been updated successfully.')
            return redirect('accounts:profile')
    else:
        user_form = UserProfileForm(instance=request.user)
        
        profile_form = None
        if request.user.user_type == 'student' and hasattr(request.user, 'student_profile'):
            profile_form = StudentProfileForm(instance=request.user.student_profile)
        elif request.user.user_type == 'teacher' and hasattr(request.user, 'teacher_profile'):
            profile_form = TeacherProfileForm(instance=request.user.teacher_profile)
    
    context = {
        'user_form': user_form,
        'profile_form': profile_form
    }
    
    return render(request, 'accounts/edit_profile.html', context)

@login_required
def change_password(request):
    """Change password view"""
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your password has been changed successfully.')
            return redirect('accounts:profile')
    else:
        form = PasswordChangeForm(request.user)
    
    return render(request, 'accounts/change_password.html', {'form': form})

@login_required
def settings(request):
    """User settings view"""
    return render(request, 'accounts/settings.html')

def password_reset(request):
    """Password reset view (placeholder)"""
    return render(request, 'accounts/password_reset.html')
