from django import forms
from .models import Task


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task

        fields = [
            'title',
            'description',
            'deadline'
        ]

        widgets = {
            'deadline': forms.DateInput(
                attrs={'type': 'date'}
            )
        }

class TeacherCommentForm(forms.ModelForm):
    class Meta:
        model = Task

        fields = [
            'teacher_comment'
        ]