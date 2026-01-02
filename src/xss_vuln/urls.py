from django.urls import path
from . import views

urlpatterns = [
    path('profile/<int:user_id>/', views.profile_view, name='profile_view'),
    path('add-friend/', views.add_friend, name='add_friend'),
    path('update-bio/', views.update_bio, name='update_bio'),
]
