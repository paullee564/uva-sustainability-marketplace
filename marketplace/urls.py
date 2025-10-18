from django.urls import path
from . import views

urlpatterns = [
<<<<<<< HEAD
    path('moderator/', views.moderator_dashboard, name='moderator_dashboard'),
=======
    path('', views.home, name="home"),
    path('explore/', views.explore, name="explore"),
    path('post-login/', views.post_login, name="post_login"),
    path('user-home/', views.user_home, name="user_home"),
    path('moderator-home/', views.moderator_home, name="moderator_home"),
>>>>>>> a342d417ca5aaacdf8c1f1f59b2f4ce557ed6876
]