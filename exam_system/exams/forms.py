from django import forms
from django.utils import timezone
from .models import Subject, Exam, Question, Choice, ExamEnrollment

class SubjectForm(forms.ModelForm):
    class Meta:
        model = Subject
        fields = ['name', 'code', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if field_name == 'description':
                field.widget.attrs['class'] = 'form-control'
            else:
                field.widget.attrs['class'] = 'form-control'

class ExamForm(forms.ModelForm):
    class Meta:
        model = Exam
        fields = ['title', 'description', 'subject', 'exam_type', 'difficulty', 
                 'total_marks', 'passing_marks', 'duration_minutes', 'start_time', 
                 'end_time', 'instructions', 'allow_retake', 'show_results_immediately', 
                 'randomize_questions', 'is_active']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
            'instructions': forms.Textarea(attrs={'rows': 4}),
            'start_time': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'end_time': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if field_name in ['subject', 'exam_type', 'difficulty']:
                field.widget.attrs['class'] = 'form-select'
            elif field_name in ['allow_retake', 'show_results_immediately', 'randomize_questions', 'is_active']:
                field.widget.attrs['class'] = 'form-check-input'
            else:
                field.widget.attrs['class'] = 'form-control'

    def clean(self):
        cleaned_data = super().clean()
        start_time = cleaned_data.get('start_time')
        end_time = cleaned_data.get('end_time')
        
        if start_time and end_time:
            if start_time >= end_time:
                raise forms.ValidationError("End time must be after start time.")
            
            if start_time < timezone.now():
                raise forms.ValidationError("Start time cannot be in the past.")
        
        passing_marks = cleaned_data.get('passing_marks')
        total_marks = cleaned_data.get('total_marks')
        
        if passing_marks and total_marks:
            if passing_marks > total_marks:
                raise forms.ValidationError("Passing marks cannot be greater than total marks.")
        
        return cleaned_data

class QuestionForm(forms.ModelForm):
    class Meta:
        model = Question
        fields = ['question_text', 'question_type', 'marks', 'order', 'explanation']
        widgets = {
            'question_text': forms.Textarea(attrs={'rows': 4}),
            'explanation': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if field_name == 'question_type':
                field.widget.attrs['class'] = 'form-select'
            else:
                field.widget.attrs['class'] = 'form-control'

class ChoiceForm(forms.ModelForm):
    class Meta:
        model = Choice
        fields = ['choice_text', 'is_correct', 'order']
        widgets = {
            'choice_text': forms.TextInput(attrs={'placeholder': 'Enter choice text'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['choice_text'].widget.attrs['class'] = 'form-control'
        self.fields['is_correct'].widget.attrs['class'] = 'form-check-input'
        self.fields['order'].widget.attrs['class'] = 'form-control'

# Formset for handling multiple choices
ChoiceFormSet = forms.inlineformset_factory(
    Question, Choice, form=ChoiceForm, extra=4, can_delete=True
)

class ExamEnrollmentForm(forms.ModelForm):
    class Meta:
        model = ExamEnrollment
        fields = ['exam']

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        if user:
            # Only show available exams that the student hasn't enrolled in
            enrolled_exams = ExamEnrollment.objects.filter(student=user).values_list('exam_id', flat=True)
            self.fields['exam'].queryset = Exam.objects.filter(
                is_active=True,
                start_time__gte=timezone.now()
            ).exclude(id__in=enrolled_exams)
        
        self.fields['exam'].widget.attrs['class'] = 'form-select'

class ExamSearchForm(forms.Form):
    SEARCH_CHOICES = (
        ('', 'All Exams'),
        ('upcoming', 'Upcoming'),
        ('active', 'Active'),
        ('completed', 'Completed'),
    )
    
    DIFFICULTY_CHOICES = (
        ('', 'All Difficulties'),
        ('easy', 'Easy'),
        ('medium', 'Medium'),
        ('hard', 'Hard'),
    )
    
    search_query = forms.CharField(
        max_length=100, 
        required=False, 
        widget=forms.TextInput(attrs={
            'placeholder': 'Search exams...', 
            'class': 'form-control'
        })
    )
    status = forms.ChoiceField(
        choices=SEARCH_CHOICES, 
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    difficulty = forms.ChoiceField(
        choices=DIFFICULTY_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    subject = forms.ModelChoiceField(
        queryset=Subject.objects.all(),
        required=False,
        empty_label="All Subjects",
        widget=forms.Select(attrs={'class': 'form-select'})
    )

class QuickExamForm(forms.ModelForm):
    """Simplified form for quick exam creation"""
    class Meta:
        model = Exam
        fields = ['title', 'subject', 'duration_minutes', 'total_marks', 'start_time', 'end_time']
        widgets = {
            'start_time': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'end_time': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if field_name == 'subject':
                field.widget.attrs['class'] = 'form-select'
            else:
                field.widget.attrs['class'] = 'form-control'