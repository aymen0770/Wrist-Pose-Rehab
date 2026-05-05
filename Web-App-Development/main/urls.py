from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.login_page, name='login'),
    path('register/', views.register, name='register'),
    path('logout/', views.logout_page, name='logout'),
    path('pricing/', views.pricing, name='pricing'),
    path('profile/<str:username>/', views.profile, name='profile'),
    path('wrist-pose-estimation/', views.wrist_pose_estimation, name='wrist-pose-estimation')
]
