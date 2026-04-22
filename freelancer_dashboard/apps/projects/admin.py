from django.contrib import admin
from .models import Client, Project, Task, ProjectImage


class ProjectImageInline(admin.TabularInline):
    model = ProjectImage
    extra = 1


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'company', 'user', 'created_at']
    search_fields = ['name', 'email', 'company']
    list_filter = ['created_at']


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ['title', 'client', 'user', 'status', 'budget', 'deadline']
    search_fields = ['title', 'client__name']
    list_filter = ['status', 'created_at']
    inlines = [ProjectImageInline]


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ['title', 'project', 'priority', 'status', 'due_date']
    search_fields = ['title', 'project__title']
    list_filter = ['status', 'priority']


@admin.register(ProjectImage)
class ProjectImageAdmin(admin.ModelAdmin):
    list_display = ['project', 'image', 'created_at']
