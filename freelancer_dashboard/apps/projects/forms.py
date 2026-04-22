from django import forms
from .models import Client, Project, Task


class ClientForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = ['name', 'email', 'company', 'phone', 'address', 'notes']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'input-field', 'placeholder': 'Client Name'}),
            'email': forms.EmailInput(attrs={'class': 'input-field', 'placeholder': 'client@email.com'}),
            'company': forms.TextInput(attrs={'class': 'input-field', 'placeholder': 'Company Name'}),
            'phone': forms.TextInput(attrs={'class': 'input-field', 'placeholder': 'Phone Number'}),
            'address': forms.Textarea(attrs={'class': 'input-field', 'rows': 2, 'placeholder': 'Address'}),
            'notes': forms.Textarea(attrs={'class': 'input-field', 'rows': 3, 'placeholder': 'Additional notes...'}),
        }


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['title', 'client', 'description', 'status', 'budget', 'deadline']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'input-field', 'placeholder': 'Project Title'}),
            'client': forms.Select(attrs={'class': 'input-field'}),
            'description': forms.Textarea(attrs={'class': 'input-field', 'rows': 4, 'placeholder': 'Project description...'}),
            'status': forms.Select(attrs={'class': 'input-field'}),
            'budget': forms.NumberInput(attrs={'class': 'input-field', 'placeholder': '0.00', 'step': '0.01'}),
            'deadline': forms.DateInput(attrs={'class': 'input-field', 'type': 'date'}),
        }

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['client'].queryset = Client.objects.filter(user=user)


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['title', 'description', 'priority', 'status', 'due_date']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'input-field', 'placeholder': 'Task title'}),
            'description': forms.Textarea(attrs={'class': 'input-field', 'rows': 2, 'placeholder': 'Description...'}),
            'priority': forms.Select(attrs={'class': 'input-field'}),
            'status': forms.Select(attrs={'class': 'input-field'}),
            'due_date': forms.DateInput(attrs={'class': 'input-field', 'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['description'].required = False
        self.fields['status'].required = False
