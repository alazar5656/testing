from django.contrib import admin
from .models import Subject, Exam, Question, Choice, ExamEnrollment

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'created_at')
    search_fields = ('name', 'code')
    ordering = ('name',)

class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 4

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('exam', 'question_type', 'marks', 'order')
    list_filter = ('question_type', 'exam__subject', 'marks')
    search_fields = ('question_text', 'exam__title')
    raw_id_fields = ('exam',)
    inlines = [ChoiceInline]

@admin.register(Exam)
class ExamAdmin(admin.ModelAdmin):
    list_display = ('title', 'subject', 'teacher', 'exam_type', 'difficulty', 'total_marks', 'start_time', 'is_active')
    list_filter = ('subject', 'exam_type', 'difficulty', 'is_active', 'start_time')
    search_fields = ('title', 'description', 'teacher__username')
    raw_id_fields = ('teacher', 'subject')
    date_hierarchy = 'start_time'
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'description', 'subject', 'teacher')
        }),
        ('Exam Configuration', {
            'fields': ('exam_type', 'difficulty', 'total_marks', 'passing_marks', 'duration_minutes')
        }),
        ('Schedule', {
            'fields': ('start_time', 'end_time')
        }),
        ('Settings', {
            'fields': ('instructions', 'allow_retake', 'show_results_immediately', 'randomize_questions', 'is_active')
        })
    )

@admin.register(ExamEnrollment)
class ExamEnrollmentAdmin(admin.ModelAdmin):
    list_display = ('student', 'exam', 'enrolled_at', 'is_active')
    list_filter = ('is_active', 'enrolled_at', 'exam__subject')
    search_fields = ('student__username', 'exam__title')
    raw_id_fields = ('student', 'exam')
    date_hierarchy = 'enrolled_at'
