from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib.auth.models import User
from django.db.models import Count, Q
from django.http import HttpResponseNotAllowed
from django.shortcuts import render, get_object_or_404, redirect
from .models import Department, Project, Task, UserProfile
from .forms import ManagerReviewForm, ProjectForm, SignUpForm, TaskForm, TeacherCommentForm, TeacherDepartmentForm, UserEmailForm, UserProfileForm

def is_teachers(user):
    return user.groups.filter(name='teachers').exists()

def is_managers(user):
    return user.groups.filter(name='managers').exists()


def get_user_role(user):
    if is_managers(user):
        return 'Руководитель'

    if is_teachers(user):
        return 'Исполнитель'

    return 'Не указана'


def signup(request):
    if request.user.is_authenticated:
        return redirect('task_list')

    if request.method == 'POST':
        form = SignUpForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)

            return redirect('task_list')

    else:
        form = SignUpForm()

    return render(
        request,
        'registration/signup.html',
        {
            'form': form
        }
    )


@login_required
def profile(request):
    profile_obj, _ = UserProfile.objects.get_or_create(
        user=request.user
    )

    if request.method == 'POST':
        user_form = UserEmailForm(
            request.POST,
            instance=request.user
        )
        profile_form = UserProfileForm(
            request.POST,
            request.FILES,
            instance=profile_obj
        )

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()

            return redirect('profile')

    else:
        user_form = UserEmailForm(
            instance=request.user
        )
        profile_form = UserProfileForm(
            instance=profile_obj
        )

    return render(
        request,
        'registration/profile.html',
        {
            'profile': profile_obj,
            'role': get_user_role(request.user),
            'user_form': user_form,
            'profile_form': profile_form
        }
    )


@login_required
def my_teachers(request):
    if not is_managers(request.user):
        return redirect('task_list')

    teachers = User.objects.filter(
        groups__name='teachers',
        profile__manager=request.user
    ).order_by('username')

    for teacher in teachers:
        UserProfile.objects.get_or_create(
            user=teacher
        )

    teachers = teachers.select_related(
        'profile',
        'profile__department'
    )
    departments = Department.objects.annotate(
        teacher_count=Count(
            'teachers',
            filter=Q(teachers__manager=request.user)
        )
    ).order_by('name')

    return render(
        request,
        'tasks/my_teachers.html',
        {
            'teachers': teachers,
            'departments': departments,
            'department_form': TeacherDepartmentForm()
        }
    )


@login_required
def update_teacher_department(request, user_id):
    if request.method != 'POST':
        return HttpResponseNotAllowed(['POST'])

    if not is_managers(request.user):
        return redirect('task_list')

    teacher = get_object_or_404(
        User,
        id=user_id,
        groups__name='teachers',
        profile__manager=request.user
    )
    profile_obj, _ = UserProfile.objects.get_or_create(
        user=teacher
    )
    form = TeacherDepartmentForm(
        request.POST,
        instance=profile_obj
    )

    if form.is_valid():
        form.save()

    return redirect('my_teachers')


@login_required
def review_tasks(request):
    if not is_managers(request.user):
        return redirect('task_list')

    tasks = Task.objects.select_related(
        'assigned_to',
        'assigned_to__profile',
        'project',
        'project__department'
    ).filter(
        status='submitted',
        assigned_to__profile__manager=request.user
    ).order_by('-created_at')

    return render(
        request,
        'tasks/review_tasks.html',
        {
            'tasks': tasks
        }
    )


@login_required
def approve_task(request, task_id):
    if request.method != 'POST':
        return HttpResponseNotAllowed(['POST'])

    if not is_managers(request.user):
        return redirect('task_list')

    task = get_object_or_404(
        Task,
        id=task_id,
        status='submitted',
        assigned_to__profile__manager=request.user
    )

    try:
        task.approve()
    except ValueError:
        return redirect('review_tasks')

    return redirect('review_tasks')


@login_required
def request_task_revision(request, task_id):
    if request.method != 'POST':
        return HttpResponseNotAllowed(['POST'])

    if not is_managers(request.user):
        return redirect('task_list')

    task = get_object_or_404(
        Task,
        id=task_id,
        status='submitted',
        assigned_to__profile__manager=request.user
    )
    form = ManagerReviewForm(
        request.POST,
        instance=task
    )

    if form.is_valid():
        try:
            task.request_revision(
                form.cleaned_data['manager_comment']
            )
        except ValueError:
            pass

    return redirect('review_tasks')


@login_required
def create_task(request):
    print("USER:", request.user.username)
    print("GROUPS:", list(request.user.groups.values_list('name', flat=True)))
    print("IS_MANAGER:", is_managers(request.user))

    if not is_managers(request.user):
        return redirect('task_list')

    if request.method == 'POST':

        form = TaskForm(request.POST)

        if form.is_valid():

            task = form.save(commit=False)

            task.created_by = request.user

            task.save()

            return redirect('task_list')

    else:
        form = TaskForm()

    return render(
        request,
        'tasks/create_task.html',
        {
            'form': form
        }
    )


@login_required
def create_project(request):
    if not is_managers(request.user):
        return redirect('task_list')

    if request.method == 'POST':
        form = ProjectForm(request.POST)

        if form.is_valid():
            form.save()

            return redirect('task_list')

    else:
        form = ProjectForm()

    return render(
        request,
        'tasks/create_project.html',
        {
            'form': form
        }
    )


@login_required
def update_task(request, task_id):

    if not is_managers(request.user):
        return redirect('task_list')

    task = get_object_or_404(Task, id=task_id)

    if request.method == 'POST':

        form = TaskForm(
            request.POST,
            instance=task
        )

        if form.is_valid():
            form.save()

            return redirect('task_list')

    else:

        form = TaskForm(
            instance=task
        )

    return render(
        request,
        'tasks/update_task.html',
        {
            'form': form,
            'task': task
        }
    )

@login_required
def delete_task(request, task_id):

    if not is_managers(request.user):
        return redirect('task_list')

    task = get_object_or_404(Task, id=task_id)

    if task.status != 'new':
        return redirect('task_list')

    if request.method == 'POST':
        task.delete()

        return redirect('task_list')

    return render(
        request,
        'tasks/delete_task.html',
        {
            'task': task
        }
    )


@login_required
def task_list(request):
    selected_department_id = request.GET.get('department')
    selected_project_id = request.GET.get('project')
    selected_sort = request.GET.get('sort', 'department')
    teacher_department = None

    tasks = Task.objects.select_related(
        'project',
        'project__department',
        'assigned_to'
    )
    departments = Department.objects.annotate(
        task_count=Count('projects__tasks')
    ).prefetch_related('projects')
    projects = Project.objects.select_related('department')

    if is_teachers(request.user):
        profile_obj, _ = UserProfile.objects.get_or_create(
            user=request.user
        )
        teacher_department = profile_obj.department

        if teacher_department:
            tasks = tasks.filter(
                project__department=teacher_department
            )
            departments = departments.filter(
                id=teacher_department.id
            )
            projects = projects.filter(
                department=teacher_department
            )
            selected_department_id = str(teacher_department.id)
        else:
            tasks = tasks.none()
            departments = departments.none()
            projects = projects.none()
            selected_department_id = None
            selected_project_id = None

    selected_department = None
    selected_project = None

    if selected_department_id:
        selected_department = get_object_or_404(
            Department,
            id=selected_department_id
        )
        tasks = tasks.filter(
            project__department=selected_department
        )
        if not is_teachers(request.user):
            projects = projects.filter(
                department=selected_department
            )

    if selected_project_id:
        selected_project = get_object_or_404(
            Project,
            id=selected_project_id
        )
        if (
            is_teachers(request.user)
            and selected_project.department != teacher_department
        ):
            return redirect('task_list')

        tasks = tasks.filter(
            project=selected_project
        )

    sort_options = {
        'department': [
            'project__department__name',
            'project__name',
            '-created_at'
        ],
        'created': [
            '-created_at'
        ],
        'deadline': [
            'deadline',
            '-created_at'
        ],
        'status': [
            'status',
            '-created_at'
        ],
    }
    tasks = tasks.order_by(
        *sort_options.get(selected_sort, sort_options['department'])
    )

    return render(
        request,
        'tasks/task_list.html',
        {
            'tasks': tasks,
            'departments': departments,
            'projects': projects,
            'selected_department': selected_department,
            'selected_project': selected_project,
            'selected_sort': selected_sort,
            'teacher_department': teacher_department,
            'is_manager': is_managers(request.user),
            'is_teacher': is_teachers(request.user)
        }
    )


@login_required
def my_tasks(request):
    profile_obj, _ = UserProfile.objects.get_or_create(
        user=request.user
    )

    if not profile_obj.department:
        tasks = Task.objects.none()
    else:
        tasks = Task.objects.select_related(
            'project',
            'project__department'
        ).filter(
            assigned_to=request.user,
            project__department=profile_obj.department
        )

    return render(
        request,
        'tasks/my_tasks.html',
        {
            'tasks': tasks
        }
    )


@login_required
def accept_task(request, task_id):

    if request.method != 'POST':
        return HttpResponseNotAllowed(['POST'])

    if not is_teachers(request.user):
        return redirect('task_list')

    profile_obj, _ = UserProfile.objects.get_or_create(
        user=request.user
    )

    if not profile_obj.department:
        return redirect('task_list')

    task = get_object_or_404(
        Task.objects.select_related(
            'project',
            'project__department'
        ),
        id=task_id,
        project__department=profile_obj.department
    )

    try:
        task.accept(request.user)
    except ValueError:
        return redirect('task_list')

    return redirect('task_list')

@login_required
def decline_task(request, task_id):

    if request.method != 'POST':
        return HttpResponseNotAllowed(['POST'])

    if not is_teachers(request.user):
        return redirect('task_list')

    profile_obj, _ = UserProfile.objects.get_or_create(
        user=request.user
    )

    if not profile_obj.department:
        return redirect('my_tasks')

    task = get_object_or_404(
        Task.objects.select_related(
            'project',
            'project__department'
        ),
        id=task_id,
        project__department=profile_obj.department
    )

    if task.assigned_to != request.user:
        return redirect('task_list')

    try:
        task.decline()
    except ValueError:
        return redirect('my_tasks')

    return redirect('my_tasks')


@login_required
def start_task(request, task_id):

    if request.method != 'POST':
        return HttpResponseNotAllowed(['POST'])

    if not is_teachers(request.user):
        return redirect('task_list')

    profile_obj, _ = UserProfile.objects.get_or_create(
        user=request.user
    )

    if not profile_obj.department:
        return redirect('my_tasks')

    task = get_object_or_404(
        Task.objects.select_related(
            'project',
            'project__department'
        ),
        id=task_id,
        project__department=profile_obj.department
    )

    if task.assigned_to != request.user:
        return redirect('task_list')

    try:
        task.start_work()
    except ValueError:
        return redirect('task_list')

    return redirect('my_tasks')


@login_required
def complete_task(request, task_id):

    if request.method != 'POST':
        return HttpResponseNotAllowed(['POST'])

    if not is_teachers(request.user):
        return redirect('task_list')

    profile_obj, _ = UserProfile.objects.get_or_create(
        user=request.user
    )

    if not profile_obj.department:
        return redirect('my_tasks')

    task = get_object_or_404(
        Task.objects.select_related(
            'project',
            'project__department'
        ),
        id=task_id,
        project__department=profile_obj.department
    )

    if task.assigned_to != request.user:
        return redirect('task_list')

    try:
        task.complete()
    except ValueError:
        return redirect('task_list')

    return redirect('my_tasks')

@login_required
def edit_comment(request, task_id):

    if not is_teachers(request.user):
        return redirect('task_list')

    profile_obj, _ = UserProfile.objects.get_or_create(
        user=request.user
    )

    if not profile_obj.department:
        return redirect('my_tasks')

    task = get_object_or_404(
        Task.objects.select_related(
            'project',
            'project__department'
        ),
        id=task_id,
        project__department=profile_obj.department
    )

    if task.assigned_to != request.user:
        return redirect('task_list')

    if request.method == 'POST':

        form = TeacherCommentForm(
            request.POST,
            instance=task
        )

        if form.is_valid():
            form.save()

            return redirect('my_tasks')

    else:

        form = TeacherCommentForm(
            instance=task
        )

    return render(
        request,
        'tasks/edit_comment.html',
        {
            'form': form,
            'task': task
        }
    )
