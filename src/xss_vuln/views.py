from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from core.models import UserProfile, Friend
from django.contrib.auth.models import User
from django.shortcuts import render

@csrf_exempt
def profile_view(request, user_id):
    try:
        profile = UserProfile.objects.get(id=user_id)
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.first()
    
    # Get friends list
    friends = Friend.objects.filter(to_user=profile)
    friends_list = ''.join([f'<li>{friend.from_user.user.username}</li>' for friend in friends])
    
    # VULNERABLE: Directly output bio without escaping
    return render(request, "profile.html", {"profile": profile, "friends": friends, "friends_list": friends_list})

import logging
logger = logging.getLogger(__name__)

@csrf_exempt
@login_required(login_url="/accounts/login/")
def add_friend(request):
    if request.method == 'POST':
        friend_id = request.POST.get('friend_id')
        
        try:
            friend_profile = UserProfile.objects.get(id=friend_id)
            current_profile = request.user.userprofile
            
            # Check if already friends
            if not Friend.objects.filter(from_user=current_profile, to_user=friend_profile).exists():
                Friend.objects.create(from_user=current_profile, to_user=friend_profile)
                return HttpResponse(f' Added {friend_profile.user.username} as friend!')
            else:
                return HttpResponse(f' Already friends with {friend_profile.user.username}')
        except Exception as e:
            return HttpResponse(f' Error: {str(e)}')
    
    return HttpResponse('Invalid request')

@csrf_exempt
@login_required(login_url="/accounts/login/")
def update_bio(request):
    if request.method == 'POST':
        new_bio = request.POST.get('bio', '')
        request.user.userprofile.bio = new_bio
        request.user.userprofile.save()
        return render(request, "bio_updated.html")
    
    return HttpResponse('Invalid request')
