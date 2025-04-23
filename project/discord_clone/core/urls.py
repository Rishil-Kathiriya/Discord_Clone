from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('invitations/', views.my_invitations, name='my_invitations'),
    path('invitations/<int:invitation_id>/<str:action>/', views.handle_invitation, name='handle_invitation'),
    path('friends/request/<int:user_id>/', views.send_friend_request, name='send_friend_request'),
    path('friends/', views.my_friends, name='my_friends'),
    path('friends/request/<int:request_id>/<str:action>/', views.handle_friend_request, name='handle_friend_request'),
    path('friends/unfriend/<int:user_id>/', views.unfriend, name='unfriend'),
] 