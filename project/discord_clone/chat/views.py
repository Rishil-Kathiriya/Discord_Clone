from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q, Count
from .models import Message, DirectMessage, Reaction

# Create a context processor for unread messages count
def unread_messages_count(request):
    """Count unread direct messages for the current user"""
    if request.user.is_authenticated:
        count = DirectMessage.objects.filter(
            recipient=request.user,
            is_read=False
        ).count()
        
        return {
            'unread_dm_count': count
        }
    return {'unread_dm_count': 0}

# Create your views here.

@login_required
def direct_message_list(request):
    """List all direct message conversations"""
    # Get all users the current user has exchanged messages with
    sent_to_users = DirectMessage.objects.filter(sender=request.user).values_list('recipient', flat=True).distinct()
    received_from_users = DirectMessage.objects.filter(recipient=request.user).values_list('sender', flat=True).distinct()
    
    # Combine and remove duplicates
    user_ids = set(list(sent_to_users) + list(received_from_users))
    
    # Get users with conversation history
    users = User.objects.filter(id__in=user_ids)
    
    # Enhance users with last message preview and unread count
    for user in users:
        # Get the most recent message between the two users
        latest_message = DirectMessage.objects.filter(
            (Q(sender=request.user) & Q(recipient=user)) | 
            (Q(sender=user) & Q(recipient=request.user))
        ).order_by('-created_at').first()
        
        if latest_message:
            user.last_message = latest_message.content
        
        # Count unread messages from this user
        user.unread_count = DirectMessage.objects.filter(
            sender=user,
            recipient=request.user,
            is_read=False
        ).count()
    
    context = {
        'users': users,
    }
    
    return render(request, 'chat/direct_message_list.html', context)

@login_required
def direct_message_detail(request, user_id):
    """View and send direct messages to a specific user"""
    recipient = get_object_or_404(User, id=user_id)
    
    # Don't allow messaging yourself
    if recipient == request.user:
        messages.error(request, "You can't message yourself")
        return redirect('chat:direct_message_list')
    
    # Process new message from form submission
    if request.method == 'POST':
        content = request.POST.get('content', '').strip()
        if content:
            # Create new direct message
            DirectMessage.objects.create(
                sender=request.user,
                recipient=recipient,
                content=content
            )
            
            # Mark any unread messages from this user as read
            DirectMessage.objects.filter(
                sender=recipient,
                recipient=request.user,
                is_read=False
            ).update(is_read=True)
            
            # Redirect to avoid form resubmission
            return redirect('chat:direct_messages', user_id=user_id)
    
    # Get all messages between the two users
    sent_messages = DirectMessage.objects.filter(sender=request.user, recipient=recipient)
    received_messages = DirectMessage.objects.filter(sender=recipient, recipient=request.user)
    
    # Mark received messages as read
    received_messages.filter(is_read=False).update(is_read=True)
    
    # Combine and sort by creation time
    all_messages = sorted(
        list(sent_messages) + list(received_messages),
        key=lambda x: x.created_at
    )
    
    # Get list of users that the current user has conversations with for the sidebar
    dm_user_ids = set(
        list(DirectMessage.objects.filter(sender=request.user).values_list('recipient', flat=True).distinct()) +
        list(DirectMessage.objects.filter(recipient=request.user).values_list('sender', flat=True).distinct())
    )
    dm_users = User.objects.filter(id__in=dm_user_ids)
    
    # Add unread message count for each user
    for user in dm_users:
        user.unread_count = DirectMessage.objects.filter(
            sender=user,
            recipient=request.user,
            is_read=False
        ).count()
    
    context = {
        'recipient': recipient,
        'messages_list': all_messages,
        'dm_users': dm_users
    }
    
    return render(request, 'chat/direct_message_detail.html', context)

@login_required
def add_reaction(request, message_id):
    """Add a reaction to a message"""
    message = get_object_or_404(Message, id=message_id)
    
    # Check if user is a member of the server
    if not message.channel.server.members.filter(id=request.user.id).exists():
        return JsonResponse({'error': 'You are not a member of this server'}, status=403)
    
    if request.method == 'POST':
        emoji = request.POST.get('emoji', '')
        
        if not emoji:
            return JsonResponse({'error': 'Emoji is required'}, status=400)
        
        # Check if reaction already exists
        existing_reaction = Reaction.objects.filter(
            message=message,
            user=request.user,
            emoji=emoji
        ).first()
        
        if existing_reaction:
            # Remove the reaction if it already exists (toggle behavior)
            existing_reaction.delete()
            return JsonResponse({'status': 'removed'})
        else:
            # Create new reaction
            Reaction.objects.create(
                message=message,
                user=request.user,
                emoji=emoji
            )
            return JsonResponse({'status': 'added'})
    
    return JsonResponse({'error': 'Invalid request'}, status=400)

@login_required
def pin_message(request, message_id):
    """Pin or unpin a message"""
    message = get_object_or_404(Message, id=message_id)
    
    # Check if user is a member with appropriate permissions
    server = message.channel.server
    member = server.servermember_set.filter(user=request.user).first()
    
    if not member or member.role not in ['admin', 'moderator'] and server.owner != request.user:
        return JsonResponse({'error': 'You do not have permission to pin messages'}, status=403)
    
    # Toggle pin status
    message.is_pinned = not message.is_pinned
    message.save()
    
    status = 'pinned' if message.is_pinned else 'unpinned'
    return JsonResponse({'status': status})
