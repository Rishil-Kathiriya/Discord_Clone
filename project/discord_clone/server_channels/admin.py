from django.contrib import admin
from .models import Server, ServerMember, Channel

@admin.register(Server)
class ServerAdmin(admin.ModelAdmin):
    list_display = ('name', 'owner', 'created_at')
    search_fields = ('name', 'description', 'owner__username')
    list_filter = ('created_at',)

@admin.register(ServerMember)
class ServerMemberAdmin(admin.ModelAdmin):
    list_display = ('user', 'server', 'role', 'joined_at')
    search_fields = ('user__username', 'server__name', 'nickname')
    list_filter = ('role', 'joined_at')

@admin.register(Channel)
class ChannelAdmin(admin.ModelAdmin):
    list_display = ('name', 'server', 'type', 'created_at')
    search_fields = ('name', 'description', 'server__name')
    list_filter = ('type', 'created_at')
