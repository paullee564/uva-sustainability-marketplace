from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name="home"),
    path('explore/', views.explore, name="explore"),
    path('post-login/', views.post_login, name="post_login"),
    path('user-home/', views.user_home, name="user_home"),
    path('moderator-home/', views.moderator_home, name="moderator_home"),
    path('user-profile/', views.user_profile, name="user_profile"),
]