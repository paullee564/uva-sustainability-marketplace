from django.urls import path
from . import views

urlpatterns = [
    path('moderator/', views.moderator_dashboard, name='moderator_dashboard'),
]