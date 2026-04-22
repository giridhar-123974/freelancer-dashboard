from django import forms
from django.forms import inlineformset_factory
from .models import Invoice, InvoiceItem
from apps.projects.models import Client, Project


class InvoiceForm(forms.ModelForm):
    class Meta:
        model = Invoice
        fields = ['client', 'project', 'invoice_number', 'due_date', 'tax_percent', 'notes', 'status']
        widgets = {
            'client': forms.Select(attrs={'class': 'input-field', 'id': 'id_client'}),
            'project': forms.Select(attrs={'class': 'input-field', 'id': 'id_project'}),
            'invoice_number': forms.TextInput(attrs={'class': 'input-field', 'placeholder': 'INV-001'}),
            'due_date': forms.DateInput(attrs={'class': 'input-field', 'type': 'date'}),
            'tax_percent': forms.NumberInput(attrs={'class': 'input-field', 'placeholder': '0', 'step': '0.01', 'min': '0', 'max': '100'}),
            'notes': forms.Textarea(attrs={'class': 'input-field', 'rows': 3, 'placeholder': 'Payment terms, thank you note...'}),
            'status': forms.Select(attrs={'class': 'input-field'}),
        }

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['client'].queryset = Client.objects.filter(user=user)
        self.fields['project'].queryset = Project.objects.filter(user=user)
        self.fields['project'].required = False


class InvoiceItemForm(forms.ModelForm):
    class Meta:
        model = InvoiceItem
        fields = ['description', 'quantity', 'rate']
        widgets = {
            'description': forms.TextInput(attrs={'class': 'input-field item-description', 'placeholder': 'Service description'}),
            'quantity': forms.NumberInput(attrs={'class': 'input-field item-qty', 'placeholder': '1', 'step': '0.01', 'min': '0'}),
            'rate': forms.NumberInput(attrs={'class': 'input-field item-rate', 'placeholder': '0.00', 'step': '0.01', 'min': '0'}),
        }


InvoiceItemFormSet = inlineformset_factory(
    Invoice, InvoiceItem,
    form=InvoiceItemForm,
    extra=1,
    can_delete=True,
    min_num=1,
    validate_min=True,
)
