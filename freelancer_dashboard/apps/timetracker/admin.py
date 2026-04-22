from django.contrib import admin
from .models import TimeEntry


@admin.register(TimeEntry)
class TimeEntryAdmin(admin.ModelAdmin):
    list_display = ['user', 'project', 'description', 'start_time', 'end_time', 'is_running']
    list_filter = ['is_running', 'start_time']
    search_fields = ['user__username', 'project__title', 'description']
