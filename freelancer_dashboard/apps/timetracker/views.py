from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.utils import timezone
from django.db.models import Sum
import datetime
import json
from .models import TimeEntry
from .forms import TimeEntryForm
from apps.projects.models import Project, Task


@login_required
def timetracker_index(request):
    form = TimeEntryForm(request.user)
    running_entry = TimeEntry.objects.filter(user=request.user, is_running=True).first()
    today = timezone.now().date()
    today_entries = TimeEntry.objects.filter(user=request.user, start_time__date=today)
    week_start = today - datetime.timedelta(days=today.weekday())
    week_entries = TimeEntry.objects.filter(user=request.user, start_time__date__gte=week_start)

    total_week_mins = sum(e.duration_minutes() for e in week_entries)
    total_today_mins = sum(e.duration_minutes() for e in today_entries)

    # Weekly data per project for chart
    projects_data = {}
    for entry in week_entries:
        pname = entry.project.title
        if pname not in projects_data:
            projects_data[pname] = 0
        projects_data[pname] += entry.duration_minutes()

    projects = Project.objects.filter(user=request.user)

    context = {
        'form': form,
        'running_entry': running_entry,
        'today_entries': today_entries,
        'total_week_hours': round(total_week_mins / 60, 2),
        'total_today_hours': round(total_today_mins / 60, 2),
        'projects_data': json.dumps(projects_data),
        'projects': projects,
        'page_title': 'Time Tracker',
    }
    return render(request, 'timetracker/index.html', context)


@login_required
def timer_start(request):
    if request.method == 'POST':
        # Stop any running timer first
        TimeEntry.objects.filter(user=request.user, is_running=True).update(
            end_time=timezone.now(), is_running=False
        )
        form = TimeEntryForm(request.user, request.POST)
        if form.is_valid():
            entry = form.save(commit=False)
            entry.user = request.user
            entry.start_time = timezone.now()
            entry.is_running = True
            entry.save()
            messages.success(request, 'Timer started!')
        else:
            messages.error(request, 'Please select a project.')
    return redirect('timetracker')


@login_required
def timer_stop(request, pk):
    entry = get_object_or_404(TimeEntry, pk=pk, user=request.user)
    if request.method == 'POST':
        entry.end_time = timezone.now()
        entry.is_running = False
        entry.save()
        messages.success(request, f'Timer stopped. Duration: {entry.duration_display()}')
    return redirect('timetracker')


@login_required
def entry_delete(request, pk):
    entry = get_object_or_404(TimeEntry, pk=pk, user=request.user)
    if request.method == 'POST':
        entry.delete()
        messages.success(request, 'Time entry deleted.')
    return redirect('timetracker')


@login_required
def get_tasks_by_project(request):
    project_id = request.GET.get('project_id')
    tasks = []
    if project_id:
        try:
            project = Project.objects.get(pk=project_id, user=request.user)
            tasks = list(project.tasks.values('id', 'title'))
        except Project.DoesNotExist:
            pass
    return JsonResponse({'tasks': tasks})
