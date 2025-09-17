from django.db import models
from django.conf import settings
from django.utils import timezone
from exams.models import Exam, Question, Choice

class ExamAttempt(models.Model):
    STATUS_CHOICES = (
        ('started', 'Started'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('timed_out', 'Timed Out'),
        ('submitted', 'Submitted'),
    )
    
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='exam_attempts')
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name='attempts')
    start_time = models.DateTimeField(auto_now_add=True)
    end_time = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='started')
    total_marks_obtained = models.FloatField(default=0)
    percentage = models.FloatField(default=0)
    is_passed = models.BooleanField(default=False)
    time_taken_minutes = models.IntegerField(default=0)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        unique_together = ['student', 'exam']  # Remove this if retakes are allowed
    
    def __str__(self):
        return f"{self.student.username} - {self.exam.title} ({self.status})"
    
    def calculate_results(self):
        """Calculate the total marks and percentage for this attempt"""
        total_possible = self.exam.total_marks
        total_obtained = sum(answer.marks_obtained for answer in self.answers.all())
        
        self.total_marks_obtained = total_obtained
        self.percentage = (total_obtained / total_possible) * 100 if total_possible > 0 else 0
        self.is_passed = self.total_marks_obtained >= self.exam.passing_marks
        
        if self.start_time and self.end_time:
            time_diff = self.end_time - self.start_time
            self.time_taken_minutes = int(time_diff.total_seconds() / 60)
        
        self.save()
        return self.total_marks_obtained, self.percentage

class Answer(models.Model):
    attempt = models.ForeignKey(ExamAttempt, on_delete=models.CASCADE, related_name='answers')
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    selected_choice = models.ForeignKey(Choice, on_delete=models.CASCADE, null=True, blank=True)  # For MCQ
    text_answer = models.TextField(null=True, blank=True)  # For text-based questions
    marks_obtained = models.FloatField(default=0)
    is_correct = models.BooleanField(default=False)
    answered_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['attempt', 'question']
    
    def __str__(self):
        return f"{self.attempt.student.username} - {self.question} - {self.marks_obtained} marks"
    
    def save(self, *args, **kwargs):
        # Auto-calculate marks for MCQ questions
        if self.question.question_type == 'mcq' and self.selected_choice:
            if self.selected_choice.is_correct:
                self.marks_obtained = self.question.marks
                self.is_correct = True
            else:
                self.marks_obtained = 0
                self.is_correct = False
        elif self.question.question_type == 'true_false' and self.selected_choice:
            if self.selected_choice.is_correct:
                self.marks_obtained = self.question.marks
                self.is_correct = True
            else:
                self.marks_obtained = 0
                self.is_correct = False
        
        super().save(*args, **kwargs)

class ExamResult(models.Model):
    GRADE_CHOICES = (
        ('A+', 'A+ (90-100%)'),
        ('A', 'A (80-89%)'),
        ('B+', 'B+ (70-79%)'),
        ('B', 'B (60-69%)'),
        ('C+', 'C+ (50-59%)'),
        ('C', 'C (40-49%)'),
        ('F', 'F (Below 40%)'),
    )
    
    attempt = models.OneToOneField(ExamAttempt, on_delete=models.CASCADE, related_name='result')
    grade = models.CharField(max_length=5, choices=GRADE_CHOICES, null=True, blank=True)
    rank = models.IntegerField(null=True, blank=True)
    teacher_feedback = models.TextField(null=True, blank=True)
    is_published = models.BooleanField(default=False)
    published_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.attempt.student.username} - {self.attempt.exam.title} - {self.grade}"
    
    def calculate_grade(self):
        """Calculate grade based on percentage"""
        percentage = self.attempt.percentage
        
        if percentage >= 90:
            self.grade = 'A+'
        elif percentage >= 80:
            self.grade = 'A'
        elif percentage >= 70:
            self.grade = 'B+'
        elif percentage >= 60:
            self.grade = 'B'
        elif percentage >= 50:
            self.grade = 'C+'
        elif percentage >= 40:
            self.grade = 'C'
        else:
            self.grade = 'F'
        
        self.save()
        return self.grade

class ExamStatistics(models.Model):
    exam = models.OneToOneField(Exam, on_delete=models.CASCADE, related_name='statistics')
    total_attempts = models.IntegerField(default=0)
    average_score = models.FloatField(default=0)
    highest_score = models.FloatField(default=0)
    lowest_score = models.FloatField(default=0)
    pass_rate = models.FloatField(default=0)  # Percentage of students who passed
    average_time_taken = models.IntegerField(default=0)  # In minutes
    last_updated = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Statistics for {self.exam.title}"
    
    def update_statistics(self):
        """Update exam statistics based on all attempts"""
        attempts = ExamAttempt.objects.filter(exam=self.exam, status='completed')
        
        if attempts.exists():
            self.total_attempts = attempts.count()
            scores = [attempt.total_marks_obtained for attempt in attempts]
            
            self.average_score = sum(scores) / len(scores)
            self.highest_score = max(scores)
            self.lowest_score = min(scores)
            
            passed_attempts = attempts.filter(is_passed=True).count()
            self.pass_rate = (passed_attempts / self.total_attempts) * 100
            
            time_taken = [attempt.time_taken_minutes for attempt in attempts if attempt.time_taken_minutes > 0]
            if time_taken:
                self.average_time_taken = sum(time_taken) / len(time_taken)
        
        self.save()
