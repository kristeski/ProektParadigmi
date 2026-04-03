from django.urls import path

from . import views


app_name = 'quiz'

urlpatterns = [
    path('', views.home, name='home'),
    path('signup/', views.signup, name='signup'),
    path('leaderboard/', views.leaderboard, name='leaderboard'),
    path('test/', views.take_test, name='take_test'),
    path('result/', views.test_result, name='test_result'),
    path('logout/', views.user_logout, name='logout'),
]
