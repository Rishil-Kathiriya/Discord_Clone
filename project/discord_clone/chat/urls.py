from django.urls import path
from . import views

app_name = 'chat'

urlpatterns = [
    path('direct-messages/', views.direct_message_list, name='direct_message_list'),
    path('direct-messages/<int:user_id>/', views.direct_message_detail, name='direct_messages'),
    path('messages/<int:message_id>/react/', views.add_reaction, name='add_reaction'),
    path('messages/<int:message_id>/pin/', views.pin_message, name='pin_message'),
] 