from django.urls import path
from . import views

app_name = 'meet'

urlpatterns = [
    path('', views.home, name='home'),  # Page d'accueil
    path('create/', views.create_room, name='create_room'),  # Créer une salle
    path('join/', views.join_room, name='join_room'),  # Rejoindre une salle
    path('meet/<str:meeting_code>/', views.room, name='room'),  # Rejoindre une réunion
    path('meet/<str:meeting_code>/leave/', views.leave_room, name='leave_room'),  # Quitter une réunion
    path('meet/<str:meeting_code>/leave-participation/', views.leave_participation, name='leave_participation'),  # Quitter une participation
    path('meet/<str:meeting_code>/invite/', views.invite_user, name='invite_user'),  # Inviter un utilisateur
    path('meet/<str:meeting_code>/status/', views.update_participant_status, name='update_status'),  # Mettre à jour le statut
    path('invitation/<uuid:invitation_id>/accept/', views.accept_invitation, name='accept_invitation'),  # Accepter une invitation
    path('api/rooms/', views.room_list, name='room_list'),  # API liste des réunions
    path('api/user-rooms/', views.get_user_rooms, name='get_user_rooms'),  # API réunions de l'utilisateur
    path('meet/<str:meeting_code>/kick/', views.kick_participant, name='kick_participant'),  # Expulser un participant
    path('meet/<str:meeting_code>/mute/', views.mute_participant, name='mute_participant'),  # Couper le micro
    path('meet/<str:meeting_code>/disable-video/', views.disable_video_participant, name='disable_video_participant'),  # Désactiver la caméra
    path('meet/<str:meeting_code>/edit/', views.edit_room, name='edit_room'),  # Modifier une réunion
    path('meet/<str:meeting_code>/delete/', views.delete_room, name='delete_room'),  # Supprimer une réunion

]
