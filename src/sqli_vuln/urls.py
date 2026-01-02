from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.vulnerable_login, name='vulnerable_login'),
    path('verify/', views.verify_sql, name='verify_sql'),
]