from django.urls import path
from . import views

urlpatterns = [
    path('', views.timetracker_index, name='timetracker'),
    path('start/', views.timer_start, name='timer_start'),
    path('stop/<int:pk>/', views.timer_stop, name='timer_stop'),
    path('delete/<int:pk>/', views.entry_delete, name='entry_delete'),
    path('tasks/', views.get_tasks_by_project, name='get_tasks_by_project'),
]
