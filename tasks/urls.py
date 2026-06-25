from django.urls import path
from . import views

urlpatterns = [
    path('', views.task_list, name='task_list'),

    path(
        'tasks/create/',
        views.create_task,
        name='create_task'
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