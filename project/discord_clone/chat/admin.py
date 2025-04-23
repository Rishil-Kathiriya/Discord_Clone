from django.contrib import admin
from .models import Message, Attachment, Reaction, DirectMessage

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('user', 'channel', 'content_preview', 'is_pinned', 'created_at')
    search_fields = ('content', 'user__username', 'channel__name')
    list_filter = ('is_pinned', 'created_at')
    
    def content_preview(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Content'

@admin.register(Attachment)
class AttachmentAdmin(admin.ModelAdmin):
    list_display = ('message', 'file', 'uploaded_at')
    search_fields = ('message__content', 'file')
    list_filter = ('uploaded_at',)

@admin.register(Reaction)
class ReactionAdmin(admin.ModelAdmin):
    list_display = ('message', 'emoji', 'user_count', 'created_at')
    search_fields = ('emoji', 'message__content')
    list_filter = ('created_at',)
    
    def user_count(self, obj):
        return obj.users.count()
    user_count.short_description = 'Users'

@admin.register(DirectMessage)
class DirectMessageAdmin(admin.ModelAdmin):
    list_display = ('sender', 'recipient', 'content_preview', 'is_read', 'created_at')
    search_fields = ('content', 'sender__username', 'recipient__username')
    list_filter = ('is_read', 'created_at')
    
    def content_preview(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Content'
