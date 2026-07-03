from django.contrib import admin
from .models import Department, Project, Task, UserProfile


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'description'
    )

    search_fields = (
        'name',
        'description'
    )


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'department',
        'created_at'
    )

    list_filter = (
        'department',
        'created_at'
    )

    search_fields = (
        'name',
        'description',
        'department__name'
    )


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = (
        'user',
        'manager',
        'department',
        'birth_date',
        'phone'
    )

    search_fields = (
        'user__username',
        'user__email',
        'manager__username',
        'phone'
    )


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'project',
        'status',
        'assigned_to',
        'created_by',
        'deadline',
        'created_at'
    )

    list_filter = (
        'project__department',
        'project',
        'status',
        'deadline',
        'created_at'
    )

    search_fields = (
        'title',
        'description'
    )
