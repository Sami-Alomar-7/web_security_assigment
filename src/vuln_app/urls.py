from django.urls import path, include
from django.http import HttpResponse
from django.contrib import admin
from django.shortcuts import render
from django.conf import settings
from django.conf.urls.static import static

def home(request):
    return render(request, 'home.html')

urlpatterns = [
    path('', home, name='home'),
    path('admin/', admin.site.urls),
    path('csrf/', include('csrf_vuln.urls')),
    path('xss/', include('xss_vuln.urls')),
    path('sqli/', include('sqli_vuln.urls')),
    path('accounts/', include('core.urls')),
] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)