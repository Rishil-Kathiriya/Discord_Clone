from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, PasswordChangeForm
from .models import Profile
from server_channels.models import Server
from core.models import Friendship
from django.db import models

def login_view(request):
    """User login view"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        if not username or not password:
            messages.error(request, 'Please enter both username and password')
            return render(request, 'users/login.html')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            # Set online status to True
            user.profile.online = True
            user.profile.save()
            messages.success(request, 'Successfully logged in!')
            return redirect('core:home')
        else:
            messages.error(request, 'Invalid username or password')
    
    return render(request, 'users/login.html')

def logout_view(request):
    """User logout view"""
    if request.user.is_authenticated:
        # Set online status to False before logout
        request.user.profile.online = False
        request.user.profile.save()
    logout(request)
    return redirect('core:home')

def register(request):
    """User registration view"""
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            # Set online status to True for new users
            user.profile.online = True
            user.profile.save()
            messages.success(request, 'Account created successfully!')
            return redirect('core:home')
    else:
        form = UserCreationForm()
    
    return render(request, 'users/register.html', {'form': form})

@login_required
def profile(request):
    """User profile view"""
    owned_servers = Server.objects.filter(owner=request.user)
    joined_servers = Server.objects.filter(members=request.user).exclude(owner=request.user)
    
    context = {
        'owned_servers': owned_servers,
        'joined_servers': joined_servers,
    }
    
    return render(request, 'users/profile.html', context)

@login_required
def edit_profile(request):
    """Edit user profile view"""
    if request.method == 'POST':
        user = request.user
        profile = user.profile
        
        # Update user info
        user.username = request.POST.get('username', user.username)
        user.email = request.POST.get('email', user.email)
        user.save()
        
        # Update profile info
        profile.bio = request.POST.get('bio', profile.bio)
        profile.status = request.POST.get('status', profile.status)
        
        # Handle avatar upload
        if 'avatar' in request.FILES:
            profile.avatar = request.FILES['avatar']
        
        profile.save()
        messages.success(request, 'Profile updated successfully')
        return redirect('users:profile')
    
    return render(request, 'users/edit_profile.html')

@login_required
def change_password(request):
    """Change user password view"""
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            # Update the session to prevent logging out
            update_session_auth_hash(request, user)
            messages.success(request, 'Your password was successfully updated!')
            return redirect('users:profile')
        else:
            for error in form.errors.values():
                messages.error(request, error)
    else:
        form = PasswordChangeForm(request.user)
    
    return render(request, 'users/change_password.html', {'form': form})

@login_required
def view_user_profile(request, user_id):
    """View another user's profile"""
    target_user = get_object_or_404(User, id=user_id)
    
    # Don't show the view profile page if it's the current user
    if target_user == request.user:
        return redirect('users:profile')
    
    # Check if they are friends
    are_friends = Friendship.objects.filter(
        (models.Q(user1=request.user) & models.Q(user2=target_user)) | 
        (models.Q(user1=target_user) & models.Q(user2=request.user))
    ).exists()
    
    # Get servers they're both members of
    mutual_servers = Server.objects.filter(members=request.user).filter(members=target_user)
    
    context = {
        'target_user': target_user,
        'are_friends': are_friends,
        'mutual_servers': mutual_servers,
    }
    
    return render(request, 'users/view_profile.html', context)

@login_required
def delete_account(request):
    """Delete user account view"""
    # Check if the user owns any servers
    owned_servers = Server.objects.filter(owner=request.user)
    
    # Set a context variable for owned servers instead of redirecting
    owns_servers = owned_servers.exists()
    
    if request.method == 'POST':
        # Only process POST if user doesn't own servers
        if not owns_servers:
            # Check if the confirmation checkbox was checked
            if 'confirm_delete' in request.POST:
                user = request.user
                # Log the user out first (this also sets online status to False via logout_view)
                logout(request)
                # Delete the user account which will cascade to profile via OneToOneField
                user.delete()
                messages.success(request, 'Your account has been permanently deleted.')
                return redirect('core:home')
            else:
                messages.error(request, 'You must confirm that you understand this action is permanent.')
    
    # Always render the template with context
    context = {
        'owns_servers': owns_servers,
        'owned_servers': owned_servers if owns_servers else None
    }
    return render(request, 'users/delete_account.html', context)
