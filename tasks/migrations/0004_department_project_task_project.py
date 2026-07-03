import django.db.models.deletion
from django.db import migrations, models


DEPARTMENTS = [
    (
        'Администрация',
        'Организационные задачи, приказы, документы'
    ),
    (
        'Учебная часть',
        'Расписание, учебные планы, нагрузка преподавателей'
    ),
    (
        'IT-отдел',
        'Обслуживание компьютеров, настройка ПО, ремонт техники'
    ),
    (
        'Бухгалтерия',
        'Зарплата, закупки, отчётность'
    ),
]


def create_departments_and_projects(apps, schema_editor):
    Department = apps.get_model('tasks', 'Department')
    Project = apps.get_model('tasks', 'Project')

    for name, description in DEPARTMENTS:
        department, _ = Department.objects.get_or_create(
            name=name,
            defaults={
                'description': description
            }
        )
        Project.objects.get_or_create(
            department=department,
            name='Общие задачи',
            defaults={
                'description': 'Базовый проект отдела'
            }
        )


def remove_departments_and_projects(apps, schema_editor):
    Department = apps.get_model('tasks', 'Department')
    Department.objects.filter(
        name__in=[name for name, _ in DEPARTMENTS]
    ).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('tasks', '0003_userprofile'),
    ]

    operations = [
        migrations.CreateModel(
            name='Department',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=100, unique=True, verbose_name='Название')),
                ('description', models.TextField(verbose_name='Описание')),
            ],
            options={
                'verbose_name': 'Отдел',
                'verbose_name_plural': 'Отделы',
            },
        ),
        migrations.CreateModel(
            name='Project',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=150, verbose_name='Название')),
                ('description', models.TextField(blank=True, verbose_name='Описание')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')),
                ('department', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='projects', to='tasks.department', verbose_name='Отдел')),
            ],
            options={
                'verbose_name': 'Проект',
                'verbose_name_plural': 'Проекты',
                'unique_together': {('department', 'name')},
            },
        ),
        migrations.AddField(
            model_name='task',
            name='project',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='tasks', to='tasks.project', verbose_name='Проект'),
        ),
        migrations.RunPython(
            create_departments_and_projects,
            remove_departments_and_projects
        ),
    ]
