from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.contrib.auth import logout

def custom_login(request):
    """Simple login page for all users"""
    error = None
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            error = "Invalid username or password"
    
    return render(request, 'login.html', {'error': error})

@login_required
def user_dashboard(request):
    """Simple dashboard after login"""
    return render(request, 'dashboard.html', {'username': request.user.username})

@login_required
def custom_logout(request):
    """Simple logout"""
    logout(request)
    return redirect('home')

def database_view(request):
    """Display raw passwords from database"""
    from django.contrib.auth.models import User
    users = User.objects.all().order_by('username')
    return render(request, 'database_view.html', {'users': users})