from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from core.models import UserProfile
from django.shortcuts import render

@csrf_exempt
@login_required(login_url='/accounts/login/')
def change_password(request):
    if request.method == 'POST':
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')
        
        if new_password and new_password == confirm_password:
            # 1. Change Django password (hashed)
            request.user.set_password(new_password)
            request.user.save()
            
            # 2. Update raw password in UserProfile
            try:
                profile = request.user.userprofile
                profile.raw_password = new_password
                profile.save()
            except UserProfile.DoesNotExist:
                UserProfile.objects.create(
                    user=request.user,
                    raw_password=new_password
                )
            
            return HttpResponse(f"""
                <!DOCTYPE html>
                <html>
                <head>
                    <title>Password Changed</title>
                    <style>
                        body {{ font-family: Arial, sans-serif; max-width: 700px; margin: 40px auto; background: #f9f9f9; }}
                        .box {{ border: 2px solid #28a745; background: #e6ffe6; padding: 20px; border-radius: 8px; }}
                        h2 {{ color: #28a745; }}
                        a {{ color: #007bff; text-decoration: none; font-weight: bold; }}
                        a:hover {{ text-decoration: underline; }}
                    </style>
                </head>
                <body>
                    <div class="box">
                        <h2>✅ Password Changed Successfully!</h2>
                        <p><strong>Username:</strong> {request.user.username}</p>
                        <p><strong>New Password (hashed):</strong> {request.user.password[:30]}...</p>
                        <p><strong>New Password (raw):</strong> {new_password}</p>
                        <p><em>Raw password stored in <code>UserProfile.raw_password</code> field</em></p>
                        <hr>
                        <p><strong>⚠️ CSRF Vulnerability Exploited!</strong></p>
                        <p>
                            <a href="/">🏠 Home</a> | 
                            <a href="/csrf/change-password/">🔄 Change Again</a>
                        </p>
                    </div>
                </body>
                </html>
            """)
        else:
            return HttpResponse("""
                <!DOCTYPE html>
                <html>
                <head>
                    <title>Password Change Error</title>
                    <style>
                        body { font-family: Arial, sans-serif; max-width: 700px; margin: 40px auto; background: #f9f9f9; }
                        .box { border: 2px solid #dc3545; background: #ffe6e6; padding: 20px; border-radius: 8px; }
                        h2 { color: #dc3545; }
                        a { color: #007bff; text-decoration: none; font-weight: bold; }
                        a:hover { text-decoration: underline; }
                    </style>
                </head>
                <body>
                    <div class="box">
                        <h2>❌ Error</h2>
                        <p>Passwords do not match or are empty.</p>
                        <p><a href="/csrf/change-password/">🔄 Try Again</a></p>
                    </div>
                </body>
                </html>
            """)
    
    # GET request - show the vulnerable form
    return render(request, 'change_password_form.html', {'username': request.user.username})