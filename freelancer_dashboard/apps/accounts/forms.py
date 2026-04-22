from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import UserProfile


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'w-full bg-dark-card border border-dark-border rounded-xl px-4 py-3 text-slate-100 placeholder-slate-500 focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary transition',
            'placeholder': 'Email or Username',
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'w-full bg-dark-card border border-dark-border rounded-xl px-4 py-3 text-slate-100 placeholder-slate-500 focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary transition',
            'placeholder': 'Password',
            'id': 'password-field',
        })
    )


class RegisterForm(UserCreationForm):
    first_name = forms.CharField(
        max_length=30,
        widget=forms.TextInput(attrs={
            'class': 'w-full bg-dark-card border border-dark-border rounded-xl px-4 py-3 text-slate-100 placeholder-slate-500 focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary transition',
            'placeholder': 'First Name',
        })
    )
    last_name = forms.CharField(
        max_length=30,
        widget=forms.TextInput(attrs={
            'class': 'w-full bg-dark-card border border-dark-border rounded-xl px-4 py-3 text-slate-100 placeholder-slate-500 focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary transition',
            'placeholder': 'Last Name',
        })
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'w-full bg-dark-card border border-dark-border rounded-xl px-4 py-3 text-slate-100 placeholder-slate-500 focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary transition',
            'placeholder': 'Email Address',
        })
    )
    hourly_rate = forms.DecimalField(
        max_digits=8,
        decimal_places=2,
        required=False,
        initial=0,
        widget=forms.NumberInput(attrs={
            'class': 'w-full bg-dark-card border border-dark-border rounded-xl px-4 py-3 text-slate-100 placeholder-slate-500 focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary transition',
            'placeholder': 'Hourly Rate (e.g. 50)',
            'step': '0.01',
        })
    )

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'username', 'email', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        input_class = 'w-full bg-dark-card border border-dark-border rounded-xl px-4 py-3 text-slate-100 placeholder-slate-500 focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary transition'
        self.fields['username'].widget.attrs.update({'class': input_class, 'placeholder': 'Username'})
        self.fields['password1'].widget.attrs.update({'class': input_class, 'placeholder': 'Password'})
        self.fields['password2'].widget.attrs.update({'class': input_class, 'placeholder': 'Confirm Password'})

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        if commit:
            user.save()
            hourly_rate = self.cleaned_data.get('hourly_rate') or 0
            try:
                profile = user.profile
                profile.hourly_rate = hourly_rate
                profile.save()
            except Exception:
                UserProfile.objects.create(user=user, hourly_rate=hourly_rate)
        return user


class ProfileForm(forms.ModelForm):
    first_name = forms.CharField(max_length=30, required=False,
        widget=forms.TextInput(attrs={'class': 'input-field', 'placeholder': 'First Name'}))
    last_name = forms.CharField(max_length=30, required=False,
        widget=forms.TextInput(attrs={'class': 'input-field', 'placeholder': 'Last Name'}))
    email = forms.EmailField(required=False,
        widget=forms.EmailInput(attrs={'class': 'input-field', 'placeholder': 'Email'}))

    class Meta:
        model = UserProfile
        fields = ['avatar', 'bio', 'phone', 'company', 'website', 'hourly_rate', 'currency', 'address']
        widgets = {
            'bio': forms.Textarea(attrs={'class': 'input-field', 'rows': 3, 'placeholder': 'Tell clients about yourself...'}),
            'phone': forms.TextInput(attrs={'class': 'input-field', 'placeholder': 'Phone Number'}),
            'company': forms.TextInput(attrs={'class': 'input-field', 'placeholder': 'Company Name'}),
            'website': forms.URLInput(attrs={'class': 'input-field', 'placeholder': 'https://yourwebsite.com'}),
            'hourly_rate': forms.NumberInput(attrs={'class': 'input-field', 'placeholder': '0.00', 'step': '0.01'}),
            'currency': forms.TextInput(attrs={'class': 'input-field', 'placeholder': 'INR'}),
            'address': forms.Textarea(attrs={'class': 'input-field', 'rows': 2, 'placeholder': 'Your address...'}),
            'avatar': forms.FileInput(attrs={'class': 'hidden', 'id': 'avatar-input'}),
        }
