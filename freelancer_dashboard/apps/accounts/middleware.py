from django.contrib.auth import login
from django.contrib.auth.models import User
from django.shortcuts import redirect


class AutoLoginMiddleware:
    """Auto-login the first user if not authenticated. Bypasses login page entirely."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # If user is not logged in, auto-login as the first user
        if not request.user.is_authenticated:
            try:
                user = User.objects.first()
                if user:
                    login(request, user)
            except Exception:
                pass

        # Skip login/register pages - redirect straight to dashboard
        if request.path in ['/accounts/login/', '/accounts/register/']:
            if request.user.is_authenticated:
                return redirect('dashboard')

        response = self.get_response(request)
        return response
