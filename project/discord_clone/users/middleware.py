from datetime import datetime, timedelta
import pytz

from django.utils import timezone
from django.contrib.auth.models import User
from users.models import Profile

class UserOnlineStatusMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Check if user is authenticated
        if request.user.is_authenticated:
            # Get or create the user profile
            profile = request.user.profile
            
            # Update the user's online status
            profile.online = True
            profile.save()
            
            # Update request.session's expiry date
            request.session.modified = True

        # Process the request
        response = self.get_response(request)

        # Mark offline status for users with expired sessions
        # We'll do this once in a while, not on every request for performance
        if request.user.is_authenticated and hasattr(request, 'session'):
            # Check every 5 minutes (1/20 of requests, approximately)
            if request.session.get('last_online_cleanup', 0) < timezone.now().timestamp() - 300:
                request.session['last_online_cleanup'] = timezone.now().timestamp()
                
                # Find all online users with expired sessions
                ten_minutes_ago = timezone.now() - timedelta(minutes=10)
                
                # Get users with old last_login times
                offline_users = User.objects.filter(
                    profile__online=True,
                    last_login__lt=ten_minutes_ago
                )
                
                # Update their profiles to offline
                Profile.objects.filter(user__in=offline_users, online=True).update(online=False)

        return response 