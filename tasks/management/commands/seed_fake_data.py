import random

from django.contrib.auth.models import Group, User
from django.core.management.base import BaseCommand, CommandError

from tasks.models import Department, Project, Task, UserProfile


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

PROJECT_NAMES = [
    'Операционные задачи',
    'Документы и согласования',
    'Планирование',
    'Поддержка процессов',
    'Срочные заявки',
]

TASK_STATUSES = [
    'new',
    'accepted',
    'in_progress',
    'submitted',
    'revision',
    'completed',
]


class Command(BaseCommand):
    help = 'Заполняет проект демонстрационными данными через Faker.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--managers',
            type=int,
            default=4
        )
        parser.add_argument(
            '--teachers',
            type=int,
            default=20
        )
        parser.add_argument(
            '--tasks',
            type=int,
            default=80
        )
        parser.add_argument(
            '--projects-per-department',
            type=int,
            default=3
        )
        parser.add_argument(
            '--password',
            default='DemoPass123!'
        )

    def handle(self, *args, **options):
        try:
            from faker import Faker
        except ImportError as exc:
            raise CommandError(
                'Пакет Faker не установлен. Установите его командой: python -m pip install Faker'
            ) from exc

        fake = Faker('ru_RU')
        Faker.seed(20260703)
        random.seed(20260703)

        managers_group, _ = Group.objects.get_or_create(name='managers')
        teachers_group, _ = Group.objects.get_or_create(name='teachers')

        departments = self.create_departments()
        projects = self.create_projects(
            fake,
            departments,
            options['projects_per_department']
        )
        managers = self.create_managers(
            fake,
            managers_group,
            options['managers'],
            options['password']
        )
        teachers = self.create_teachers(
            fake,
            teachers_group,
            managers,
            departments,
            options['teachers'],
            options['password']
        )
        self.create_tasks(
            fake,
            managers,
            teachers,
            projects,
            options['tasks']
        )

        self.stdout.write(
            self.style.SUCCESS(
                'Демо-данные созданы. '
                f'Руководителей: {len(managers)}, '
                f'исполнителей: {len(teachers)}, '
                f'проектов: {len(projects)}, '
                f'новых задач: {options["tasks"]}. '
                f'Пароль для новых пользователей: {options["password"]}'
            )
        )

    def create_departments(self):
        departments = []

        for name, description in DEPARTMENTS:
            department, _ = Department.objects.get_or_create(
                name=name,
                defaults={
                    'description': description
                }
            )
            departments.append(department)

        return departments

    def create_projects(self, fake, departments, per_department):
        projects = []

        for department in departments:
            base_project, _ = Project.objects.get_or_create(
                department=department,
                name='Общие задачи',
                defaults={
                    'description': 'Базовый проект отдела'
                }
            )
            projects.append(base_project)

            for name in PROJECT_NAMES[:per_department]:
                project, _ = Project.objects.get_or_create(
                    department=department,
                    name=name,
                    defaults={
                        'description': fake.sentence(nb_words=8)
                    }
                )
                projects.append(project)

        return projects

    def create_managers(self, fake, group, count, password):
        managers = []

        for index in range(count):
            full_name = fake.name()
            user = self.create_user(
                fake,
                prefix='manager',
                index=index,
                password=password
            )
            user.groups.add(group)
            UserProfile.objects.update_or_create(
                user=user,
                defaults={
                    'full_name': full_name,
                    'phone': fake.phone_number(),
                }
            )
            managers.append(user)

        return managers

    def create_teachers(self, fake, group, managers, departments, count, password):
        teachers = []

        for index in range(count):
            manager = random.choice(managers)
            department = random.choice(departments)
            full_name = fake.name()
            user = self.create_user(
                fake,
                prefix='teacher',
                index=index,
                password=password
            )
            user.groups.add(group)
            UserProfile.objects.update_or_create(
                user=user,
                defaults={
                    'full_name': full_name,
                    'phone': fake.phone_number(),
                    'manager': manager,
                    'department': department,
                }
            )
            teachers.append(user)

        return teachers

    def create_user(self, fake, prefix, index, password):
        username = f'{prefix}_{index + 1}_{fake.user_name()}'

        while User.objects.filter(username=username).exists():
            username = f'{prefix}_{index + 1}_{fake.user_name()}_{random.randint(100, 999)}'

        user = User.objects.create_user(
            username=username,
            email=fake.email(),
            password=password
        )

        return user

    def create_tasks(self, fake, managers, teachers, projects, count):
        teachers_by_department = {}

        for teacher in teachers:
            department = teacher.profile.department
            teachers_by_department.setdefault(department.id, []).append(teacher)

        for _ in range(count):
            project = random.choice(projects)
            status = random.choice(TASK_STATUSES)
            created_by = random.choice(managers)
            department_teachers = teachers_by_department.get(project.department_id, [])
            assigned_to = None

            if status != 'new' and department_teachers:
                assigned_to = random.choice(department_teachers)
            elif status != 'new':
                status = 'new'

            task = Task.objects.create(
                title=fake.sentence(nb_words=random.randint(3, 7)).rstrip('.'),
                description=fake.paragraph(nb_sentences=random.randint(2, 4)),
                created_by=created_by,
                assigned_to=assigned_to,
                project=project,
                status=status,
                deadline=fake.date_between(start_date='today', end_date='+60d'),
                teacher_comment=self.get_teacher_comment(fake, status),
                manager_comment=self.get_manager_comment(fake, status),
            )

            if task.status == 'revision' and not task.manager_comment:
                task.manager_comment = fake.sentence(nb_words=12)
                task.save(update_fields=['manager_comment'])

    def get_teacher_comment(self, fake, status):
        if status in ['submitted', 'revision', 'completed']:
            return fake.sentence(nb_words=12)

        return ''

    def get_manager_comment(self, fake, status):
        if status == 'revision':
            return fake.sentence(nb_words=14)

        return ''
