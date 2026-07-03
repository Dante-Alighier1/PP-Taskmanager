from django.db import models
from django.contrib.auth.models import User


class Department(models.Model):
    name = models.CharField(
        max_length=100,
        unique=True,
        verbose_name='Название'
    )

    description = models.TextField(
        verbose_name='Описание'
    )

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Отдел'
        verbose_name_plural = 'Отделы'


class Project(models.Model):
    department = models.ForeignKey(
        Department,
        on_delete=models.CASCADE,
        related_name='projects',
        verbose_name='Отдел'
    )

    name = models.CharField(
        max_length=150,
        verbose_name='Название'
    )

    description = models.TextField(
        blank=True,
        verbose_name='Описание'
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания'
    )

    def __str__(self):
        return f'{self.department.name}: {self.name}'

    class Meta:
        verbose_name = 'Проект'
        verbose_name_plural = 'Проекты'
        unique_together = ('department', 'name')


class UserProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile',
        verbose_name='Пользователь'
    )

    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='teachers',
        verbose_name='Отдел'
    )

    manager = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='teachers',
        verbose_name='Руководитель'
    )

    full_name = models.CharField(
        max_length=255,
        blank=True,
        verbose_name='ФИО'
    )

    birth_date = models.DateField(
        null=True,
        blank=True,
        verbose_name='Дата рождения'
    )

    phone = models.CharField(
        max_length=20,
        blank=True,
        verbose_name='Номер телефона'
    )

    photo = models.FileField(
        upload_to='profile_photos/',
        null=True,
        blank=True,
        verbose_name='Фотография'
    )

    def __str__(self):
        return self.user.username

    class Meta:
        verbose_name = 'Профиль пользователя'
        verbose_name_plural = 'Профили пользователей'


class Task(models.Model):
    STATUS_CHOICES = [
        ('new', 'Новое'),
        ('accepted', 'Принята'),
        ('in_progress', 'В процессе'),
        ('submitted', 'На проверке'),
        ('revision', 'Доработать'),
        ('completed', 'Выполнено'),
    ]

    title = models.CharField(
        max_length=200,
        verbose_name='Название'
    )

    description = models.TextField(
        verbose_name='Описание'
    )

    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='created_tasks',
        verbose_name='Создал'
    )

    assigned_to = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_tasks',
        verbose_name='Исполнитель'
    )

    project = models.ForeignKey(
        Project,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='tasks',
        verbose_name='Проект'
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='new',
        verbose_name='Статус'
    )

    deadline = models.DateField(
        null=True,
        blank=True,
        verbose_name='Срок выполнения'
    )

    teacher_comment = models.TextField(
        blank=True,
        verbose_name='Комментарий исполнителя'
    )

    manager_comment = models.TextField(
        blank=True,
        verbose_name='Комментарий руководителя'
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания'
    )

    def __str__(self):
        return self.title

    def accept(self, teacher):
        if self.status != 'new':
            raise ValueError('Можно принять только новую задачу')

        if not self.is_free:
            raise ValueError('Задача уже назначена')

        self.assigned_to = teacher
        self.status = 'accepted'
        self.save()

    def start_work(self):
        if self.status not in ['accepted', 'revision']:
            raise ValueError('Задача должна быть принята или возвращена на доработку')

        self.status = 'in_progress'
        self.save()

    def complete(self):
        if self.status != 'in_progress':
            raise ValueError('Отправить на проверку можно только задачу в работе')

        self.status = 'submitted'
        self.save()

    def approve(self):
        if self.status != 'submitted':
            raise ValueError('Проверить можно только задачу на проверке')

        self.status = 'completed'
        self.save()

    def request_revision(self, comment):
        if self.status != 'submitted':
            raise ValueError('На доработку можно вернуть только задачу на проверке')

        self.manager_comment = comment
        self.status = 'revision'
        self.save()

    def decline(self):
        if self.status != 'accepted':
            raise ValueError('Отказаться можно только от принятой задачи')

        self.assigned_to = None
        self.status = 'new'
        self.save()

    @property
    def is_free(self):
        return self.assigned_to is None

    class Meta:
        verbose_name = 'Задание'
        verbose_name_plural = 'Задания'
