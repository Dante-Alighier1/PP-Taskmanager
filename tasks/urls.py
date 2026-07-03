from django.urls import path
from . import views

urlpatterns = [
    path(
        'accounts/signup/',
        views.signup,
        name='signup'
    ),

    path(
        'accounts/profile/',
        views.profile,
        name='profile'
    ),

    path('', views.task_list, name='task_list'),

    path(
        'tasks/create/',
        views.create_task,
        name='create_task'
    ),

    path(
        'projects/create/',
        views.create_project,
        name='create_project'
    ),

    path(
        'tasks/<int:task_id>/update/',
        views.update_task,
        name='update_task'
    ),

    path(
        'tasks/<int:task_id>/delete/',
        views.delete_task,
        name='delete_task'
    ),

    path(
        'my-tasks/',
        views.my_tasks,
        name='my_tasks'
    ),

    path(
        'my-teachers/',
        views.my_teachers,
        name='my_teachers'
    ),

    path(
        'teachers/<int:user_id>/department/',
        views.update_teacher_department,
        name='update_teacher_department'
    ),

    path(
        'reviews/',
        views.review_tasks,
        name='review_tasks'
    ),

    path(
        'tasks/<int:task_id>/approve/',
        views.approve_task,
        name='approve_task'
    ),

    path(
        'tasks/<int:task_id>/revision/',
        views.request_task_revision,
        name='request_task_revision'
    ),

    path(
        'tasks/<int:task_id>/accept/',
        views.accept_task,
        name='accept_task'
    ),

    path(
        'tasks/<int:task_id>/decline/',
        views.decline_task,
        name='decline_task'
    ),

    path(
        'tasks/<int:task_id>/start/',
        views.start_task,
        name='start_task'
    ),

    path(
        'tasks/<int:task_id>/complete/',
        views.complete_task,
        name='complete_task'
    ),

    path(
        'tasks/<int:task_id>/comment/',
        views.edit_comment,
        name='edit_comment'
    ),
]
