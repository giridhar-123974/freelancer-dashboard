from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
import json
from .models import Client, Project, Task
from .forms import ClientForm, ProjectForm, TaskForm


@login_required
def project_list(request):
    status_filter = request.GET.get('status', 'all')
    projects = Project.objects.filter(user=request.user)
    if status_filter != 'all':
        projects = projects.filter(status=status_filter)
    context = {
        'projects': projects,
        'status_filter': status_filter,
        'total_projects': Project.objects.filter(user=request.user).count(),
        'active_count': Project.objects.filter(user=request.user, status='active').count(),
        'completed_count': Project.objects.filter(user=request.user, status='completed').count(),
        'paused_count': Project.objects.filter(user=request.user, status='paused').count(),
        'page_title': 'Projects',
    }
    return render(request, 'projects/list.html', context)


@login_required
def project_create(request):
    if request.method == 'POST':
        form = ProjectForm(request.user, request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.user = request.user
            project.save()
            messages.success(request, f'Project "{project.title}" created successfully!')
            return redirect('project_detail', pk=project.pk)
        else:
            messages.error(request, 'Please fix the errors below.')
    else:
        form = ProjectForm(request.user)
    return render(request, 'projects/create.html', {'form': form, 'page_title': 'New Project'})


@login_required
def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk, user=request.user)
    tasks_todo = project.tasks.filter(status='todo')
    tasks_progress = project.tasks.filter(status='progress')
    tasks_done = project.tasks.filter(status='done')
    task_form = TaskForm()

    if request.method == 'POST':
        task_form = TaskForm(request.POST)
        if task_form.is_valid():
            task = task_form.save(commit=False)
            task.project = project
            task.save()
            messages.success(request, 'Task added!')
            return redirect('project_detail', pk=pk)

    context = {
        'project': project,
        'tasks_todo': tasks_todo,
        'tasks_progress': tasks_progress,
        'tasks_done': tasks_done,
        'task_form': task_form,
        'time_entries': project.time_entries.all()[:10],
        'invoices': project.invoices.all(),
        'page_title': project.title,
    }
    return render(request, 'projects/detail.html', context)


@login_required
def project_edit(request, pk):
    project = get_object_or_404(Project, pk=pk, user=request.user)
    if request.method == 'POST':
        form = ProjectForm(request.user, request.POST, instance=project)
        if form.is_valid():
            form.save()
            messages.success(request, 'Project updated successfully!')
            return redirect('project_detail', pk=pk)
    else:
        form = ProjectForm(request.user, instance=project)
    return render(request, 'projects/edit.html', {'form': form, 'project': project, 'page_title': 'Edit Project'})


@login_required
def project_delete(request, pk):
    project = get_object_or_404(Project, pk=pk, user=request.user)
    if request.method == 'POST':
        title = project.title
        project.delete()
        messages.success(request, f'Project "{title}" deleted.')
        return redirect('project_list')
    return render(request, 'projects/confirm_delete.html', {'project': project, 'page_title': 'Delete Project'})


@login_required
def client_list(request):
    clients = Client.objects.filter(user=request.user)
    context = {
        'clients': clients,
        'page_title': 'Clients',
    }
    return render(request, 'projects/client_list.html', context)


@login_required
def client_create(request):
    if request.method == 'POST':
        form = ClientForm(request.POST)
        if form.is_valid():
            client = form.save(commit=False)
            client.user = request.user
            client.save()
            messages.success(request, f'Client "{client.name}" added!')
            return redirect('client_list')
    else:
        form = ClientForm()
    return render(request, 'projects/client_form.html', {'form': form, 'page_title': 'New Client'})


@login_required
def client_edit(request, pk):
    client = get_object_or_404(Client, pk=pk, user=request.user)
    if request.method == 'POST':
        form = ClientForm(request.POST, instance=client)
        if form.is_valid():
            form.save()
            messages.success(request, 'Client updated!')
            return redirect('client_list')
    else:
        form = ClientForm(instance=client)
    return render(request, 'projects/client_form.html', {'form': form, 'client': client, 'page_title': 'Edit Client'})


@login_required
def client_delete(request, pk):
    client = get_object_or_404(Client, pk=pk, user=request.user)
    if request.method == 'POST':
        client.delete()
        messages.success(request, 'Client deleted.')
        return redirect('client_list')
    return redirect('client_list')


@login_required
@require_POST
def task_update_status(request, pk):
    task = get_object_or_404(Task, pk=pk, project__user=request.user)
    try:
        data = json.loads(request.body)
        new_status = data.get('status')
        if new_status in ['todo', 'progress', 'done']:
            task.status = new_status
            task.save()
            return JsonResponse({'success': True})
    except Exception as e:
        pass
    return JsonResponse({'success': False}, status=400)


@login_required
def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk, project__user=request.user)
    project_pk = task.project.pk
    task.delete()
    messages.success(request, 'Task deleted.')
    return redirect('project_detail', pk=project_pk)
