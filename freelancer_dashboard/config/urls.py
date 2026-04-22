from django.contrib import admin 
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('apps.dashboard.urls')),
    path('accounts/', include('apps.accounts.urls')),
    path('dashboard/', include('apps.dashboard.urls')),
    path('projects/', include('apps.projects.urls')),
    path('invoices/', include('apps.invoices.urls')),
    path('timetracker/', include('apps.timetracker.urls')),
    path('ai-coach/', include('apps.ai_coach.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
