from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import Group, User
from .models import Department, Project, Task, UserProfile


class SignUpForm(UserCreationForm):
    ROLE_CHOICES = [
        ('managers', 'Руководитель'),
        ('teachers', 'Исполнитель'),
    ]

    full_name = forms.CharField(
        max_length=255,
        label='ФИО'
    )
    email = forms.EmailField(
        required=False,
        label='Электронная почта'
    )
    phone = forms.CharField(
        max_length=20,
        label='Телефон'
    )
    role = forms.ChoiceField(
        choices=ROLE_CHOICES,
        label='Роль',
        widget=forms.RadioSelect
    )
    manager = forms.ModelChoiceField(
        queryset=User.objects.none(),
        required=False,
        label='Руководитель',
        empty_label='Выберите руководителя'
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['manager'].queryset = User.objects.filter(
            groups__name='managers'
        ).order_by('username')
        self.fields['username'].label = 'Логин'
        self.fields['username'].help_text = (
            'Не больше 150 символов. Можно использовать буквы, цифры и символы @ . + - _.'
        )
        self.fields['password1'].label = 'Пароль'
        self.fields['password1'].help_text = (
            'Минимум 8 символов. Пароль не должен быть слишком простым, '
            'полностью числовым или похожим на ваши личные данные.'
        )
        self.fields['password2'].label = 'Подтверждение пароля'
        self.fields['password2'].help_text = 'Введите пароль еще раз для проверки.'

    class Meta:
        model = User
        fields = [
            'username',
            'full_name',
            'email',
            'phone',
            'password1',
            'password2',
            'role',
            'manager'
        ]

    def clean(self):
        cleaned_data = super().clean()

        if (
            cleaned_data.get('role') == 'teachers'
            and not cleaned_data.get('manager')
        ):
            self.add_error(
                'manager',
                'Выберите руководителя'
            )

        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data.get('email', '')

        if commit:
            user.save()
            group, _ = Group.objects.get_or_create(
                name=self.cleaned_data['role']
            )
            user.groups.add(group)

            profile_defaults = {
                'full_name': self.cleaned_data['full_name'],
                'phone': self.cleaned_data['phone']
            }

            if self.cleaned_data['role'] == 'teachers':
                profile_defaults['manager'] = self.cleaned_data['manager']

            UserProfile.objects.update_or_create(
                user=user,
                defaults=profile_defaults
            )

        return user


class TaskForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['project'].required = True

    class Meta:
        model = Task

        fields = [
            'title',
            'description',
            'project',
            'deadline'
        ]

        widgets = {
            'deadline': forms.DateInput(
                attrs={'type': 'date'}
            )
        }


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project

        fields = [
            'department',
            'name',
            'description'
        ]


class TeacherDepartmentForm(forms.ModelForm):
    department = forms.ModelChoiceField(
        queryset=Department.objects.all(),
        required=False,
        label='Отдел',
        empty_label='Без отдела'
    )

    class Meta:
        model = UserProfile

        fields = [
            'department'
        ]


class UserEmailForm(forms.ModelForm):
    class Meta:
        model = User

        fields = [
            'email'
        ]

        labels = {
            'email': 'Электронная почта'
        }


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile

        fields = [
            'full_name',
            'birth_date',
            'phone',
            'photo'
        ]

        widgets = {
            'birth_date': forms.DateInput(
                attrs={'type': 'date'}
            )
        }


class TeacherCommentForm(forms.ModelForm):
    class Meta:
        model = Task

        fields = [
            'teacher_comment'
        ]


class ManagerReviewForm(forms.ModelForm):
    manager_comment = forms.CharField(
        label='Комментарий к доработкам',
        widget=forms.Textarea,
        required=True
    )

    class Meta:
        model = Task

        fields = [
            'manager_comment'
        ]
