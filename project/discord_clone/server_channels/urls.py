from django.urls import path
from . import views

app_name = 'server_channels'

urlpatterns = [
    path('servers/', views.server_list, name='server_list'),
    path('servers/create/', views.create_server, name='create_server'),
    path('servers/<int:server_id>/', views.server_detail, name='server_detail'),
    path('servers/<int:server_id>/edit/', views.edit_server, name='edit_server'),
    path('servers/<int:server_id>/delete/', views.delete_server, name='delete_server'),
    path('servers/<int:server_id>/invite/', views.send_invitation, name='send_invitation'),
    path('servers/<int:server_id>/transfer-ownership/', views.transfer_ownership, name='transfer_ownership'),
    path('servers/<int:server_id>/channels/create/', views.create_channel, name='create_channel'),
    path('servers/<int:server_id>/channels/<int:channel_id>/', views.channel_detail, name='channel_detail'),
    path('servers/<int:server_id>/channels/<int:channel_id>/delete/', views.delete_channel, name='delete_channel'),
    path('servers/<int:server_id>/channels/<int:channel_id>/send/', views.send_message, name='send_message'),
    path('servers/<int:server_id>/channels/<int:channel_id>/messages/<int:message_id>/edit/', views.edit_message, name='edit_message'),
    path('messages/<int:message_id>/delete/', views.delete_message, name='delete_message'),
    path('messages/<int:message_id>/react/', views.toggle_reaction, name='toggle_reaction'),
    path('api/check-username/', views.check_username, name='check_username'),
] 