from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register_user, name='register_user'),
    path('message/', views.process_message, name='process_message'),  # Новый endpoint
    path('users/', views.user_list, name='user_list'),
    path('users/<int:telegram_id>/', views.user_detail, name='user_detail'),
]