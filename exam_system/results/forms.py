from django import forms
from django.db.models import Q
from .models import ExamAttempt, Answer, ExamResult
from exams.models import Exam, Question, Choice

class ExamAnswerForm(forms.Form):
    """Form for answering exam questions"""
    
    def __init__(self, question, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.question = question
        
        if question.question_type == 'mcq':
            choices = [(choice.id, choice.choice_text) for choice in question.choices.all()]
            self.fields['answer'] = forms.ChoiceField(
                choices=choices,
                widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
                required=False
            )
        elif question.question_type == 'true_false':
            self.fields['answer'] = forms.ChoiceField(
                choices=[(1, 'True'), (0, 'False')],
                widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
                required=False
            )
        elif question.question_type in ['short_answer', 'essay']:
            rows = 3 if question.question_type == 'short_answer' else 8
            self.fields['answer'] = forms.CharField(
                widget=forms.Textarea(attrs={
                    'rows': rows, 
                    'class': 'form-control',
                    'placeholder': f'Enter your {question.get_question_type_display().lower()} here...'
                }),
                required=False
            )

class ExamAttemptForm(forms.ModelForm):
    class Meta:
        model = ExamAttempt
        fields = []  # We'll handle answers separately

class ResultFilterForm(forms.Form):
    GRADE_CHOICES = [('', 'All Grades')] + list(ExamResult.GRADE_CHOICES)
    STATUS_CHOICES = [('', 'All Status')] + list(ExamAttempt.STATUS_CHOICES)
    
    exam = forms.ModelChoiceField(
        queryset=Exam.objects.all(),
        required=False,
        empty_label="All Exams",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    grade = forms.ChoiceField(
        choices=GRADE_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    status = forms.ChoiceField(
        choices=STATUS_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    date_from = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
    )
    
    date_to = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
    )

class TeacherFeedbackForm(forms.ModelForm):
    class Meta:
        model = ExamResult
        fields = ['teacher_feedback', 'is_published']
        widgets = {
            'teacher_feedback': forms.Textarea(attrs={
                'rows': 4, 
                'class': 'form-control',
                'placeholder': 'Enter feedback for the student...'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['is_published'].widget.attrs['class'] = 'form-check-input'

class ManualGradingForm(forms.Form):
    """Form for manually grading text-based answers"""
    marks_obtained = forms.FloatField(
        min_value=0,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.5'
        })
    )
    
    feedback = forms.CharField(
        widget=forms.Textarea(attrs={
            'rows': 3,
            'class': 'form-control',
            'placeholder': 'Enter feedback for this answer...'
        }),
        required=False
    )

class ExamStatisticsFilterForm(forms.Form):
    exam = forms.ModelChoiceField(
        queryset=Exam.objects.all(),
        required=False,
        empty_label="Select an exam",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    date_from = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
    )
    
    date_to = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
    )

class BulkActionForm(forms.Form):
    ACTION_CHOICES = (
        ('', 'Select Action'),
        ('publish_results', 'Publish Results'),
        ('unpublish_results', 'Unpublish Results'),
        ('delete_attempts', 'Delete Attempts'),
    )
    
    action = forms.ChoiceField(
        choices=ACTION_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    selected_items = forms.CharField(widget=forms.HiddenInput())

class ExamReportForm(forms.Form):
    REPORT_TYPES = (
        ('summary', 'Summary Report'),
        ('detailed', 'Detailed Report'),
        ('analytics', 'Analytics Report'),
    )
    
    FORMAT_CHOICES = (
        ('pdf', 'PDF'),
        ('excel', 'Excel'),
        ('csv', 'CSV'),
    )
    
    exam = forms.ModelChoiceField(
        queryset=Exam.objects.all(),
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    report_type = forms.ChoiceField(
        choices=REPORT_TYPES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    format = forms.ChoiceField(
        choices=FORMAT_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    include_student_details = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    
    include_question_analysis = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )