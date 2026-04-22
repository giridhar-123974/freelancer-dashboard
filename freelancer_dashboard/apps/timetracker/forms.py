from django import forms
from .models import TimeEntry
from apps.projects.models import Project, Task


class TimeEntryForm(forms.ModelForm):
    class Meta:
        model = TimeEntry
        fields = ['project', 'task', 'description']
        widgets = {
            'project': forms.Select(attrs={'class': 'input-field', 'id': 'timer-project'}),
            'task': forms.Select(attrs={'class': 'input-field', 'id': 'timer-task'}),
            'description': forms.TextInput(attrs={
                'class': 'input-field',
                'placeholder': 'What are you working on?',
                'id': 'timer-description',
            }),
        }

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['project'].queryset = Project.objects.filter(user=user)
        self.fields['task'].queryset = Task.objects.none()
        self.fields['task'].required = False
        if 'project' in self.data:
            try:
                project_id = int(self.data.get('project'))
                self.fields['task'].queryset = Task.objects.filter(project__id=project_id)
            except (ValueError, TypeError):
                pass
        elif self.instance.pk and self.instance.project:
            self.fields['task'].queryset = Task.objects.filter(project=self.instance.project)
