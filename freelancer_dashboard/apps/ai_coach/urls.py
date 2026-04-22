from django.urls import path
from . import views

urlpatterns = [
    path('', views.ai_chat, name='ai_chat'),
    path('send/', views.ai_send, name='ai_send'),
    path('new/', views.ai_new_chat, name='ai_new_chat'),
    path('delete/<int:pk>/', views.ai_delete_conversation, name='ai_delete_conversation'),
]
