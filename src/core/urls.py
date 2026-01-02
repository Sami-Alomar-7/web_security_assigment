from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('login/', views.custom_login, name='login'),
    path('logout/', views.custom_logout, name='logout'),
    path('dashboard/', views.user_dashboard, name='dashboard'),
    path('database-view/', views.database_view, name='database_view'),
]