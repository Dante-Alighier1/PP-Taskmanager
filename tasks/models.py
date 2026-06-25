from django.db import models
from django.contrib.auth.models import User


class Task(models.Model):

    STATUS_CHOICES = [
        ('new', 'Новое'),
        ('accepted', 'Принято'),
        ('in_progress', 'В процессе'),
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
        verbose_name='Комментарий преподавателя'
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания'
    )

    def __str__(self):
        return self.title

    def accept(self, teachers):

        if self.status != 'new':
            raise ValueError(
                'Можно принять только новую задачу'
            )

        if not self.is_free:
            raise ValueError(
                'Задача уже назначена'
            )

        self.assigned_to = teachers
        self.status = 'accepted'
        self.save()

    def start_work(self):
        if self.status != 'accepted':
            raise ValueError('Задача должна быть сначала принята')

        self.status = 'in_progress'
        self.save()

    def complete(self):
        if self.status != 'in_progress':
            raise ValueError('Нельзя завершить задачу, которая не находится в работе')

        self.status = 'completed'
        self.save()

    def decline(self):
        if self.status != 'accepted':
            raise ValueError(
                'Отказаться можно только от принятой задачи'
            )

        self.assigned_to = None
        self.status = 'new'
        self.save()

    @property
    def is_free(self):
        return self.assigned_to is None

    class Meta:
        verbose_name = 'Задание'
        verbose_name_plural = 'Задания'