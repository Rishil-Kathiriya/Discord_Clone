from django.db import models
from django.contrib.auth.models import User

class Server(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    icon = models.ImageField(upload_to='server_icons/', default='server_icons/default.png')
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='owned_servers')
    members = models.ManyToManyField(User, through='ServerMember', related_name='servers')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.name
    
    def get_admins(self):
        """Get all admin users for this server"""
        admin_members = ServerMember.objects.filter(server=self, role__in=['admin', 'moderator'])
        return [member.user for member in admin_members]

class ServerMember(models.Model):
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('moderator', 'Moderator'),
        ('member', 'Member'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    server = models.ForeignKey(Server, on_delete=models.CASCADE)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='member')
    nickname = models.CharField(max_length=100, blank=True)
    joined_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('user', 'server')
    
    def __str__(self):
        return f"{self.user.username} in {self.server.name}"

class Channel(models.Model):
    TYPE_CHOICES = [
        ('text', 'Text Channel'),
        ('voice', 'Voice Channel'),
    ]
    
    name = models.CharField(max_length=100)
    description = models.CharField(max_length=200, blank=True)
    server = models.ForeignKey(Server, on_delete=models.CASCADE, related_name='channels')
    type = models.CharField(max_length=5, choices=TYPE_CHOICES, default='text')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.name} ({self.get_type_display()}) - {self.server.name}"
