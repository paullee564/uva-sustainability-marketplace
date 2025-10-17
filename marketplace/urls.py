from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name="home"),
    path('explore/', views.explore, name="explore"),
    path('post-login/', views.post_login, name="post_login")
]