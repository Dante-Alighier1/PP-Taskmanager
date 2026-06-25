from django.contrib.auth.decorators import login_required
from django.http import HttpResponseNotAllowed
from django.shortcuts import render, get_object_or_404, redirect
from .models import Task
from .forms import TaskForm, TeacherCommentForm

def is_teachers(user):
    return user.groups.filter(name='teachers').exists()

def is_managers(user):
    return user.groups.filter(name='managers').exists()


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
def update_task(request, task_id):

    if not is_managers(request.user):
        return redirect('task_list')

    task = get_object_or_404(Task, id=task_id)

    if task.status != 'new':
        return redirect('task_list')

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
    tasks = Task.objects.all()

    return render(
        request,
        'tasks/task_list.html',
        {
            'tasks': tasks
        }
    )


@login_required
def my_tasks(request):
    tasks = Task.objects.filter(
        assigned_to=request.user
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

    task = get_object_or_404(Task, id=task_id)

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

    task = get_object_or_404(Task, id=task_id)

    if task.assigned_to != request.user:
        return redirect('task_list')

    try:
        task.decline()
    except ValueError:
        return redirect('task_list')

    return redirect('my_tasks')


@login_required
def start_task(request, task_id):

    if request.method != 'POST':
        return HttpResponseNotAllowed(['POST'])

    if not is_teachers(request.user):
        return redirect('task_list')

    task = get_object_or_404(Task, id=task_id)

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

    task = get_object_or_404(Task, id=task_id)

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

    task = get_object_or_404(Task, id=task_id)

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