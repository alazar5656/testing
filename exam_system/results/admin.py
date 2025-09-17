from django.contrib import admin
from .models import ExamAttempt, Answer, ExamResult, ExamStatistics

@admin.register(ExamAttempt)
class ExamAttemptAdmin(admin.ModelAdmin):
    list_display = ('student', 'exam', 'status', 'total_marks_obtained', 'percentage', 'is_passed', 'start_time')
    list_filter = ('status', 'is_passed', 'exam__subject', 'start_time')
    search_fields = ('student__username', 'exam__title')
    raw_id_fields = ('student', 'exam')
    date_hierarchy = 'start_time'
    readonly_fields = ('start_time', 'created_at', 'updated_at')

@admin.register(Answer)
class AnswerAdmin(admin.ModelAdmin):
    list_display = ('attempt', 'question', 'marks_obtained', 'is_correct', 'answered_at')
    list_filter = ('is_correct', 'question__question_type', 'answered_at')
    search_fields = ('attempt__student__username', 'question__question_text')
    raw_id_fields = ('attempt', 'question', 'selected_choice')
    readonly_fields = ('answered_at',)

@admin.register(ExamResult)
class ExamResultAdmin(admin.ModelAdmin):
    list_display = ('attempt', 'grade', 'rank', 'is_published', 'published_at', 'created_at')
    list_filter = ('grade', 'is_published', 'published_at', 'attempt__exam__subject')
    search_fields = ('attempt__student__username', 'attempt__exam__title')
    raw_id_fields = ('attempt',)
    readonly_fields = ('created_at',)

@admin.register(ExamStatistics)
class ExamStatisticsAdmin(admin.ModelAdmin):
    list_display = ('exam', 'total_attempts', 'average_score', 'highest_score', 'lowest_score', 'pass_rate', 'last_updated')
    list_filter = ('exam__subject', 'last_updated')
    search_fields = ('exam__title',)
    raw_id_fields = ('exam',)
    readonly_fields = ('last_updated',)
