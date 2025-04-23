from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from server_channels.models import Server, ServerMember
from .models import Invitation, FriendRequest, Friendship
from django.db import models

# Context processor for pending invitations count
def pending_invitations_count(request):
    """Context processor to count pending invitations"""
    if request.user.is_authenticated:
        # Count pending invitations that haven't been seen
        server_invites = Invitation.objects.filter(
            invitee=request.user,
            status='pending',
            seen=False
        ).count()
        
        # Also count friend requests
        friend_requests = FriendRequest.objects.filter(
            receiver=request.user,
            status='pending',
            seen=False
        ).count()
        
        # Total count
        total_count = server_invites + friend_requests
        
        return {
            'pending_invitations_count': total_count,
            'pending_friend_requests': friend_requests,
            'pending_server_invites': server_invites
        }
    return {
        'pending_invitations_count': 0,
        'pending_friend_requests': 0,
        'pending_server_invites': 0
    }

def home(request):
    """Home page view"""
    if request.user.is_authenticated:
        servers = request.user.servers.all()
        return render(request, 'core/home.html', {'servers': servers})
    else:
        return render(request, 'core/landing.html')

def about(request):
    """About page view"""
    return render(request, 'core/about.html')

@login_required
def my_invitations(request):
    """View pending server invitations"""
    # Get pending invitations for the user
    invitations = Invitation.objects.filter(
        invitee=request.user,
        status='pending'
    ).select_related('server', 'inviter')
    
    # Mark friend requests as seen
    FriendRequest.objects.filter(
        receiver=request.user,
        status='pending',
        seen=False
    ).update(seen=True)
    
    # Mark invitations as seen
    Invitation.objects.filter(
        invitee=request.user,
        status='pending',
        seen=False
    ).update(seen=True)
    
    return render(request, 'core/my_invitations.html', {
        'invitations': invitations
    })

@login_required
def handle_invitation(request, invitation_id, action):
    """Accept or reject a server invitation"""
    invitation = get_object_or_404(
        Invitation, 
        id=invitation_id, 
        invitee=request.user,
        status='pending'
    )
    
    if action == 'accept':
        # Add user to server
        ServerMember.objects.create(
            user=request.user,
            server=invitation.server,
            role='member'
        )
        invitation.status = 'accepted'
        invitation.save()
        
        messages.success(request, f"You've joined {invitation.server.name}")
        return redirect('server_channels:server_detail', server_id=invitation.server.id)
    
    elif action == 'reject':
        invitation.status = 'rejected'
        invitation.save()
        messages.info(request, f"You declined the invitation to {invitation.server.name}")
    
    return redirect('core:my_invitations')

@login_required
def send_friend_request(request, user_id):
    """Send a friend request to another user"""
    if request.method == 'POST':
        receiver = get_object_or_404(User, id=user_id)
        
        # Don't allow sending friend requests to yourself
        if receiver == request.user:
            messages.error(request, "You can't send a friend request to yourself.")
            return redirect('core:home')
        
        # Check if a friend request already exists
        existing_request = FriendRequest.objects.filter(
            sender=request.user, 
            receiver=receiver,
            status__in=['pending', 'accepted']
        ).first()
        
        if existing_request:
            if existing_request.status == 'pending':
                messages.info(request, f"You already sent a friend request to {receiver.username}.")
            else:
                messages.info(request, f"You are already friends with {receiver.username}.")
            
            # Return to the user's profile page
            return redirect('users:view_user_profile', user_id=user_id)
        
        # Check if the other user already sent a request
        reverse_request = FriendRequest.objects.filter(
            sender=receiver, 
            receiver=request.user,
            status='pending'
        ).first()
        
        if reverse_request:
            # Auto-accept the existing request
            reverse_request.status = 'accepted'
            reverse_request.save()
            
            # Create friendship
            Friendship.objects.create(user1=request.user, user2=receiver)
            
            messages.success(request, f"You are now friends with {receiver.username}!")
        else:
            # Create new friend request
            FriendRequest.objects.create(
                sender=request.user,
                receiver=receiver,
                status='pending',
                seen=False
            )
            
            messages.success(request, f"Friend request sent to {receiver.username}.")
        
        # Return to the user's profile page
        return redirect('users:view_user_profile', user_id=user_id)
    
    # If not POST, redirect to the user's profile
    return redirect('users:view_user_profile', user_id=user_id)

@login_required
def my_friends(request):
    """View user's friends list"""
    # Get all friendships where the current user is involved
    friendships = Friendship.objects.filter(
        models.Q(user1=request.user) | models.Q(user2=request.user)
    ).select_related('user1', 'user2')
    
    # Extract friend objects from the friendships
    friends = []
    for friendship in friendships:
        if friendship.user1 == request.user:
            friends.append(friendship.user2)
        else:
            friends.append(friendship.user1)
    
    # Get pending friend requests sent by the user
    sent_requests = FriendRequest.objects.filter(
        sender=request.user,
        status='pending'
    ).select_related('receiver')
    
    # Get pending friend requests received by the user
    received_requests = FriendRequest.objects.filter(
        receiver=request.user,
        status='pending'
    ).select_related('sender')
    
    # Mark received friend requests as seen
    FriendRequest.objects.filter(
        receiver=request.user,
        status='pending',
        seen=False
    ).update(seen=True)
    
    # Handle user search
    search_query = request.GET.get('search', '')
    search_results = []
    
    if search_query:
        # Search for users by username
        search_results = User.objects.filter(
            username__icontains=search_query
        ).exclude(
            id=request.user.id  # Exclude current user
        )[:10]  # Limit to 10 results
        
        # Get existing friend IDs
        friend_ids = [friend.id for friend in friends]
        
        # Get IDs of users with pending sent requests
        sent_request_user_ids = sent_requests.values_list('receiver_id', flat=True)
        
        # Get IDs of users with pending received requests
        received_request_user_ids = received_requests.values_list('sender_id', flat=True)
        
        # Add relationship status to search results
        for user in search_results:
            if user.id in friend_ids:
                user.relationship = 'friend'
            elif user.id in sent_request_user_ids:
                user.relationship = 'sent_request'
            elif user.id in received_request_user_ids:
                user.relationship = 'received_request'
            else:
                user.relationship = 'none'
    
    return render(request, 'core/my_friends.html', {
        'friends': friends,
        'sent_requests': sent_requests,
        'received_requests': received_requests,
        'search_query': search_query,
        'search_results': search_results
    })

@login_required
def handle_friend_request(request, request_id, action):
    """Accept, reject, or cancel a friend request"""
    # For accept/reject actions, the receiver is the current user
    if action in ['accept', 'reject']:
        friend_request = get_object_or_404(
            FriendRequest,
            id=request_id,
            receiver=request.user,
            status='pending'
        )
        
        if action == 'accept':
            # Update request status
            friend_request.status = 'accepted'
            friend_request.save()
            
            # Create friendship
            Friendship.objects.create(
                user1=request.user,
                user2=friend_request.sender
            )
            
            messages.success(request, f"You are now friends with {friend_request.sender.username}!")
        
        elif action == 'reject':
            # Update request status
            friend_request.status = 'rejected'
            friend_request.save()
            
            messages.info(request, f"You declined the friend request from {friend_request.sender.username}")
    
    # For cancel action, the sender is the current user
    elif action == 'cancel':
        friend_request = get_object_or_404(
            FriendRequest,
            id=request_id,
            sender=request.user,
            status='pending'
        )
        
        # Delete the request
        friend_request.delete()
        
        messages.info(request, f"You canceled the friend request to {friend_request.receiver.username}")
    
    return redirect('core:my_friends')

@login_required
def unfriend(request, user_id):
    """Remove a user from friends list"""
    if request.method == 'POST':
        friend = get_object_or_404(User, id=user_id)
        
        # Find and delete the friendship
        friendship = Friendship.objects.filter(
            (models.Q(user1=request.user) & models.Q(user2=friend)) | 
            (models.Q(user1=friend) & models.Q(user2=request.user))
        ).first()
        
        if friendship:
            friendship.delete()
            messages.success(request, f"You are no longer friends with {friend.username}.")
        else:
            messages.error(request, f"You are not friends with {friend.username}.")
    
    return redirect('core:my_friends')
