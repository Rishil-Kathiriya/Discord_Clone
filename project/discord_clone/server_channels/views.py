from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponseForbidden
from django.contrib.auth.models import User
from .models import Server, Channel, ServerMember
from chat.models import Message, Reaction
from .forms import ChannelForm
from core.models import Invitation

@login_required
def server_list(request):
    """List all servers the user is a member of"""
    servers = request.user.servers.all()
    return render(request, 'channels/server_list.html', {'servers': servers})

@login_required
def create_server(request):
    """Create a new server"""
    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description', '')
        
        if not name:
            messages.error(request, 'Server name is required')
            return render(request, 'channels/create_server.html')
        
        server = Server.objects.create(
            name=name,
            description=description,
            owner=request.user
        )
        
        # Handle server icon upload
        if 'icon' in request.FILES:
            server.icon = request.FILES['icon']
            server.save()
        
        # Add the creator as a member with admin role
        ServerMember.objects.create(
            user=request.user,
            server=server,
            role='admin'
        )
        
        messages.success(request, f'Server "{name}" created successfully')
        return redirect('server_channels:server_detail', server_id=server.id)
    
    return render(request, 'channels/create_server.html')

@login_required
def server_detail(request, server_id):
    """View a server and its channels"""
    server = get_object_or_404(Server, id=server_id)
    
    # Check if user is a member of this server
    if not server.members.filter(id=request.user.id).exists():
        messages.error(request, 'You are not a member of this server')
        return redirect('server_channels:server_list')
    
    channels = server.channels.all()
    members = ServerMember.objects.filter(server=server)
    
    # Count online members
    online_members_count = server.members.filter(profile__online=True).count()
    
    # Check if user is admin
    is_admin = False
    if request.user == server.owner:
        is_admin = True
    else:
        member = ServerMember.objects.filter(server=server, user=request.user).first()
        if member and member.role in ['admin', 'moderator']:
            is_admin = True
    
    return render(request, 'channels/server_detail.html', {
        'server': server,
        'channels': channels,
        'members': members,
        'online_members_count': online_members_count,
        'user_is_admin': is_admin
    })

@login_required
def edit_server(request, server_id):
    """Edit a server"""
    server = get_object_or_404(Server, id=server_id)
    
    # Check if user is the owner of this server
    if server.owner != request.user:
        messages.error(request, 'Only the server owner can edit the server')
        return redirect('server_channels:server_detail', server_id=server.id)
    
    if request.method == 'POST':
        server.name = request.POST.get('name', server.name)
        server.description = request.POST.get('description', server.description)
        
        # Handle server icon upload
        if 'icon' in request.FILES:
            server.icon = request.FILES['icon']
        
        server.save()
        messages.success(request, 'Server updated successfully')
        return redirect('server_channels:server_detail', server_id=server.id)
    
    return render(request, 'channels/edit_server.html', {'server': server})

@login_required
def create_channel(request, server_id):
    """Create a new channel in a server"""
    server = get_object_or_404(Server, id=server_id)
    
    # Check if user is an admin or the owner
    is_admin = False
    if request.user == server.owner:
        is_admin = True
    else:
        member = ServerMember.objects.filter(server=server, user=request.user).first()
        if member and member.role in ['admin', 'moderator']:
            is_admin = True
    
    if not is_admin:
        messages.error(request, 'You do not have permission to create channels. Only server owners, admins, and moderators can create channels.')
        return redirect('server_channels:server_detail', server_id=server.id)
    
    if request.method == 'POST':
        form = ChannelForm(request.POST)
        if form.is_valid():
            channel = form.save(commit=False)
            channel.server = server
            channel.save()
            messages.success(request, f'Channel "{channel.name}" created successfully')
            return redirect('server_channels:server_detail', server_id=server.id)
    else:
        form = ChannelForm()
    
    return render(request, 'channels/create_channel.html', {
        'server': server,
        'form': form
    })

@login_required
def channel_detail(request, server_id, channel_id):
    """View a channel and its messages"""
    server = get_object_or_404(Server, id=server_id)
    channel = get_object_or_404(Channel, id=channel_id, server=server)
    
    # Check if user is a member of this server
    if not server.members.filter(id=request.user.id).exists():
        messages.error(request, 'You are not a member of this server')
        return redirect('server_channels:server_list')
    
    # Get channel messages and rename to avoid conflict with Django messages
    channel_messages = channel.messages.all().order_by('created_at')
    
    # Count online members
    online_members_count = server.members.filter(profile__online=True).count()
    
    # Check if user is admin
    is_admin = False
    if request.user == server.owner:
        is_admin = True
    else:
        member = ServerMember.objects.filter(server=server, user=request.user).first()
        if member and member.role in ['admin', 'moderator']:
            is_admin = True
    
    return render(request, 'channels/channel_detail.html', {
        'server': server,
        'channel': channel,
        'channel_messages': channel_messages,  # Use the correct variable name to avoid conflicts
        'online_members_count': online_members_count,  # Add online members count
        'user_is_admin': is_admin
    })

@login_required
def send_message(request, server_id, channel_id):
    """Send a message in a channel"""
    server = get_object_or_404(Server, id=server_id)
    channel = get_object_or_404(Channel, id=channel_id, server=server)
    
    # Check if user is a member of this server
    if not server.members.filter(id=request.user.id).exists():
        messages.error(request, 'You are not a member of this server')
        return redirect('server_channels:server_list')
    
    if request.method == 'POST':
        content = request.POST.get('content')
        
        if content:
            # Create a new message - content is already formatted by the client
            # No need to alter the content as the template will handle the formatting
            message = channel.messages.create(
                user=request.user,
                content=content
            )
            
            # If this is an AJAX request, return JSON response
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({
                    'status': 'success',
                    'message': {
                        'id': message.id,
                        'content': message.content,
                        'user': message.user.username,
                        'created_at': message.created_at.strftime('%b %d, %Y %I:%M %p')
                    }
                })
        
        # Redirect back to the channel
        return redirect('server_channels:channel_detail', server_id=server.id, channel_id=channel.id)
    
    # GET requests should be redirected to the channel detail page
    return redirect('server_channels:channel_detail', server_id=server.id, channel_id=channel.id)

@login_required
def send_invitation(request, server_id):
    """Send an invitation to join a server"""
    server = get_object_or_404(Server, id=server_id)
    context = {'server': server}
    
    # Check if user has permission to invite
    member = ServerMember.objects.filter(server=server, user=request.user).first()
    if not member or member.role not in ['admin', 'moderator'] and server.owner != request.user:
        messages.error(request, "You don't have permission to invite users")
        return redirect('server_channels:server_detail', server_id=server.id)
    
    if request.method == 'POST':
        username = request.POST.get('username')
        context['username'] = username  # Add username to context to preserve it in the form
        
        try:
            invitee = User.objects.get(username=username)
            
            # Check if already a member
            if server.members.filter(id=invitee.id).exists():
                context['error_message'] = f"{username} is already a member of this server"
                return render(request, 'channels/send_invitation.html', context)
            
            # Check if invitation already exists
            if Invitation.objects.filter(server=server, invitee=invitee, status='pending').exists():
                context['error_message'] = f"An invitation for {username} is already pending"
                return render(request, 'channels/send_invitation.html', context)
            
            # Create invitation
            Invitation.objects.create(
                server=server,
                inviter=request.user,
                invitee=invitee,
                status='pending',
                seen=False
            )
            
            messages.success(request, f"Invitation sent to {username}")
            return redirect('server_channels:server_detail', server_id=server.id)
            
        except User.DoesNotExist:
            # Use custom context variable instead of messages framework
            context['error_message'] = f"User '{username}' does not exist. The user must have a CommuneX account before they can be invited. You may want to ask them to register first."
            return render(request, 'channels/send_invitation.html', context)
    
    return render(request, 'channels/send_invitation.html', context)

@login_required
def edit_message(request, server_id, channel_id, message_id):
    """Edit a message"""
    server = get_object_or_404(Server, id=server_id)
    channel = get_object_or_404(Channel, id=channel_id, server=server)
    message = get_object_or_404(Message, id=message_id, channel=channel)
    
    # Check if user is the message owner
    if message.user != request.user:
        messages.error(request, "You can only edit your own messages")
        return redirect('server_channels:channel_detail', server_id=server.id, channel_id=channel.id)
    
    if request.method == 'POST':
        content = request.POST.get('content')
        
        if content:
            message.content = content
            message.edited = True
            message.save()
            
            # If this is an AJAX request, return JSON response
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({
                    'status': 'success',
                    'message': {
                        'id': message.id,
                        'content': message.content,
                        'edited': message.edited
                    }
                })
        
        # Redirect back to the channel
        return redirect('server_channels:channel_detail', server_id=server.id, channel_id=channel.id)
    
    # GET requests should be redirected to the channel detail page
    return redirect('server_channels:channel_detail', server_id=server.id, channel_id=channel.id)

@login_required
def delete_message(request, message_id):
    """Delete a message"""
    message = get_object_or_404(Message, id=message_id)
    
    # Check if user is the message owner
    if message.user != request.user:
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'status': 'error', 'message': 'You can only delete your own messages'}, status=403)
        messages.error(request, "You can only delete your own messages")
        return redirect('server_channels:channel_detail', server_id=message.channel.server.id, channel_id=message.channel.id)
    
    # Get the channel info before deleting the message
    server_id = message.channel.server.id
    channel_id = message.channel.id
    
    # Delete the message
    message.delete()
    
    # If this is an AJAX request, return JSON response
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'status': 'success'})
    
    # Redirect back to the channel
    messages.success(request, "Message deleted successfully")
    return redirect('server_channels:channel_detail', server_id=server_id, channel_id=channel_id)

@login_required
def toggle_reaction(request, message_id):
    """Add or remove a reaction to a message"""
    message = get_object_or_404(Message, id=message_id)
    
    # Check if user is a member of the server
    if not message.channel.server.members.filter(id=request.user.id).exists():
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'status': 'error', 'message': 'You are not a member of this server'}, status=403)
        messages.error(request, "You are not a member of this server")
        return redirect('server_channels:server_list')
    
    if request.method == 'POST':
        emoji = request.POST.get('emoji')
        
        if emoji:
            # Try to get existing reaction with this emoji
            reaction, created = Reaction.objects.get_or_create(
                message=message,
                emoji=emoji
            )
            
            # Toggle user's reaction
            if request.user in reaction.users.all():
                reaction.users.remove(request.user)
                # If no users left with this reaction, delete it
                if reaction.users.count() == 0:
                    reaction.delete()
            else:
                reaction.users.add(request.user)
            
            # If this is an AJAX request, return JSON response
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({
                    'status': 'success',
                    'reaction': {
                        'id': reaction.id if not reaction.pk else None,
                        'emoji': emoji,
                        'count': reaction.users.count() if reaction.pk else 0,
                        'user_reacted': request.user in reaction.users.all() if reaction.pk else False
                    }
                })
    
    # Redirect back to the channel
    return redirect('server_channels:channel_detail', server_id=message.channel.server.id, channel_id=message.channel.id)

@login_required
def delete_server(request, server_id):
    """Delete a server"""
    server = get_object_or_404(Server, id=server_id)
    
    # Check if user is the owner of this server
    if server.owner != request.user:
        messages.error(request, 'Only the server owner can delete the server')
        return redirect('server_channels:server_detail', server_id=server.id)
    
    if request.method == 'POST':
        server_name = server.name
        server.delete()
        messages.success(request, f'Server "{server_name}" has been deleted')
        return redirect('server_channels:server_list')
    
    return render(request, 'channels/delete_server.html', {'server': server})

@login_required
def delete_channel(request, server_id, channel_id):
    """Delete a channel"""
    server = get_object_or_404(Server, id=server_id)
    channel = get_object_or_404(Channel, id=channel_id, server=server)
    
    # Check if user has permission to delete the channel
    if request.user != server.owner:
        member = ServerMember.objects.filter(server=server, user=request.user).first()
        if not member or member.role not in ['admin', 'moderator']:
            messages.error(request, 'You do not have permission to delete channels')
            return redirect('server_channels:channel_detail', server_id=server.id, channel_id=channel.id)
    
    if request.method == 'POST':
        channel_name = channel.name
        channel.delete()
        messages.success(request, f'Channel "{channel_name}" has been deleted')
        return redirect('server_channels:server_detail', server_id=server.id)
    
    return render(request, 'channels/delete_channel.html', {'server': server, 'channel': channel})

@login_required
def transfer_ownership(request, server_id):
    """Transfer ownership of a server to another member"""
    server = get_object_or_404(Server, id=server_id)
    
    # Check if user is the owner of this server
    if server.owner != request.user:
        messages.error(request, 'Only the server owner can transfer ownership')
        return redirect('server_channels:server_detail', server_id=server.id)
    
    # Get all server members except the current owner
    members = ServerMember.objects.filter(server=server).exclude(user=request.user)
    
    if request.method == 'POST':
        new_owner_id = request.POST.get('new_owner')
        
        if not new_owner_id:
            messages.error(request, 'Please select a member to transfer ownership to')
            return render(request, 'channels/transfer_ownership.html', {'server': server, 'members': members})
        
        try:
            new_owner = User.objects.get(id=new_owner_id)
            
            # Check if the new owner is a member of the server
            if not server.members.filter(id=new_owner.id).exists():
                messages.error(request, 'The selected user is not a member of this server')
                return render(request, 'channels/transfer_ownership.html', {'server': server, 'members': members})
            
            # Transfer ownership
            server.owner = new_owner
            server.save()
            
            # Update the member roles
            # Make the previous owner an admin
            ServerMember.objects.filter(server=server, user=request.user).update(role='admin')
            # Make the new owner an admin if not already
            ServerMember.objects.filter(server=server, user=new_owner).update(role='admin')
            
            messages.success(request, f'Ownership of "{server.name}" has been transferred to {new_owner.username}')
            return redirect('server_channels:server_detail', server_id=server.id)
            
        except User.DoesNotExist:
            messages.error(request, 'The selected user does not exist')
            return render(request, 'channels/transfer_ownership.html', {'server': server, 'members': members})
    
    return render(request, 'channels/transfer_ownership.html', {'server': server, 'members': members})

@login_required
def check_username(request):
    """API endpoint to check if a username exists"""
    username = request.GET.get('username', '')
    exists = User.objects.filter(username=username).exists()
    return JsonResponse({'exists': exists})
