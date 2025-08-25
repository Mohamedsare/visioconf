# meet/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from django.db import models
import json
from .models import Room, Participant, Message, RoomInvitation

@login_required
def home(request):
    """Page d'accueil avec liste des réunions disponibles style Google Meet"""
    # Récupérer les réunions créées par l'utilisateur
    my_rooms = Room.objects.filter(
        created_by=request.user,
        is_active=True
    ).order_by('-created_at')
    
    # Récupérer les réunions publiques (pas créées par l'utilisateur)
    public_rooms = Room.objects.filter(
        is_public=True,
        is_active=True
    ).exclude(created_by=request.user).order_by('-created_at')
    
    # Récupérer les réunions où l'utilisateur est participant (mais pas créateur)
    participant_rooms = Room.objects.filter(
        participants__user=request.user,
        participants__is_online=True,
        is_active=True
    ).exclude(created_by=request.user).distinct()
    
    # Récupérer les réunions planifiées (créées par l'utilisateur ou publiques)
    scheduled_rooms = Room.objects.filter(
        is_active=True,
        scheduled_at__isnull=False
    ).filter(
        models.Q(created_by=request.user) | models.Q(is_public=True)
    ).order_by('scheduled_at')
    
    # Récupérer les invitations en attente
    pending_invitations = RoomInvitation.objects.filter(
        invited_user=request.user,
        is_accepted=False
    ).select_related('room', 'invited_by')
    
    context = {
        'my_rooms': my_rooms,
        'public_rooms': public_rooms,
        'participant_rooms': participant_rooms,
        'scheduled_rooms': scheduled_rooms,
        'pending_invitations': pending_invitations,
    }
    return render(request, 'meet/home.html', context)

@login_required
def create_room(request):
    """Créer une nouvelle réunion de visioconférence style Google Meet"""
    if request.method == 'POST':
        room_name = request.POST.get('room_name')
        description = request.POST.get('description', '')
        scheduled_at = request.POST.get('scheduled_at')
        duration = int(request.POST.get('duration', 60))
        max_participants = int(request.POST.get('max_participants', 5000))
        
        # Options avancées
        waiting_room_enabled = request.POST.get('waiting_room_enabled') == 'true'
        recording_enabled = request.POST.get('recording_enabled') == 'true'
        chat_enabled = request.POST.get('chat_enabled') == 'true'
        screen_sharing_enabled = request.POST.get('screen_sharing_enabled') == 'true'
        is_public = request.POST.get('is_public') == 'true'
        
        if room_name:
            # Créer la réunion avec le nouveau modèle
            room = Room.objects.create(
                name=room_name,
                description=description,
                created_by=request.user,
                max_participants=max_participants,
                scheduled_at=scheduled_at if scheduled_at else None,
                duration=duration,
                waiting_room_enabled=waiting_room_enabled,
                recording_enabled=recording_enabled,
                chat_enabled=chat_enabled,
                screen_sharing_enabled=screen_sharing_enabled,
                is_public=is_public
            )
            
            # Ajouter le créateur comme premier participant et modérateur
            Participant.objects.create(
                room=room,
                user=request.user,
                display_name=request.user.get_full_name() or request.user.username,
                is_online=True,
                is_moderator=True,
                is_in_waiting_room=False,
                approved_at=timezone.now()
            )
            
            messages.success(request, f'Réunion "{room_name}" créée avec succès! Code: {room.meeting_code}')
            
            # Redirection selon le type de réunion
            if scheduled_at:
                # Réunion planifiée : retour à l'accueil
                # Convertir la chaîne en datetime pour le formatage
                from datetime import datetime
                scheduled_datetime = datetime.fromisoformat(scheduled_at.replace('T', ' '))
                formatted_date = scheduled_datetime.strftime("%d/%m/%Y à %H:%M")
                messages.info(request, f'Votre réunion est planifiée pour le {formatted_date}. Vous recevrez une notification quand il sera temps de la rejoindre.')
                return redirect('meet:home')
            else:
                # Réunion instantanée : rejoindre directement
                return redirect('meet:room', meeting_code=room.meeting_code)
    
    return render(request, 'meet/create_room.html')

@login_required
def join_room(request):
    """Rejoindre une réunion existante avec son code"""
    if request.method == 'POST':
        meeting_code = request.POST.get('meeting_code', '').strip().upper()
        
        if meeting_code:
            try:
                room = Room.objects.get(meeting_code=meeting_code, is_active=True)
                
                # Vérifier si l'utilisateur peut rejoindre la réunion
                if not room.can_join():
                    messages.error(request, 'Cette réunion est pleine ou inactive.')
                    return redirect('meet:home')
                
                # Vérifier si l'utilisateur est déjà participant
                participant, created = Participant.objects.get_or_create(
                    room=room,
                    user=request.user,
                    defaults={
                        'display_name': request.user.get_full_name() or request.user.username,
                        'is_online': True,
                        'is_in_waiting_room': room.waiting_room_enabled
                    }
                )
                
                if not created:
                    # Mettre à jour le statut en ligne
                    participant.is_online = True
                    participant.save()
                
                messages.success(request, f'Vous avez rejoint la réunion "{room.name}"!')
                return redirect('meet:room', meeting_code=room.meeting_code)
                
            except Room.DoesNotExist:
                messages.error(request, f'La réunion avec le code "{meeting_code}" n\'existe pas.')
                return redirect('meet:home')
    
    return redirect('meet:home')

@login_required
def room(request, meeting_code):
    """Rejoindre une réunion de visioconférence par son code"""
    room = get_object_or_404(Room, meeting_code=meeting_code, is_active=True)
    
    # Vérifier si l'utilisateur peut rejoindre la salle
    if not room.can_join():
        messages.error(request, 'Cette salle est pleine ou inactive.')
        return redirect('meet:home')
    
    # Vérifier si l'utilisateur est déjà participant
    participant, created = Participant.objects.get_or_create(
        room=room,
        user=request.user,
        defaults={
            'display_name': request.user.get_full_name() or request.user.username,
            'is_online': True,
            'is_moderator': room.created_by == request.user  # Le créateur est modérateur
        }
    )
    
    if not created:
        # Mettre à jour le statut en ligne
        participant.is_online = True
        participant.save()
    
    # Récupérer les participants en ligne et les sérialiser
    online_participants = room.participants.filter(is_online=True)
    participants_data = []
    for p in online_participants:
        participants_data.append({
            'user_id': p.user.id,
            'display_name': p.display_name,
            'is_muted': p.is_muted,
            'is_video_off': p.is_video_off,
            'is_online': p.is_online
        })
    
    # Récupérer les derniers messages et les sérialiser
    recent_messages = room.messages.filter(message_type='chat').order_by('-created_at')[:50]
    messages_data = []
    for msg in recent_messages:
        messages_data.append({
            'sender': msg.sender.display_name,
            'content': msg.content,
            'timestamp': msg.created_at.strftime('%H:%M')
        })
    
    context = {
        'room': room,
        'participant': participant,
        'online_participants': participants_data,
        'recent_messages': messages_data,
    }
    return render(request, 'meet/room.html', context)

@login_required
def leave_room(request, meeting_code):
    """Quitter une réunion de visioconférence"""
    room = get_object_or_404(Room, meeting_code=meeting_code)
    participant = get_object_or_404(Participant, room=room, user=request.user)
    
    # Marquer le participant comme ayant quitté
    participant.leave_room()
    
    # Ajouter un message système
    Message.objects.create(
        room=room,
        sender=participant,
        content=f"{participant.display_name} a quitté la salle",
        message_type='system'
    )
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'status': 'success',
            'message': f'Vous avez quitté la réunion "{room.name}".'
        })
    
    messages.info(request, f'Vous avez quitté la réunion "{room.name}".')
    return redirect('meet:home')

@login_required
def leave_participation(request, meeting_code):
    """Quitter une participation (pour les réunions où on n'est pas créateur)"""
    room = get_object_or_404(Room, meeting_code=meeting_code)
    participant = get_object_or_404(Participant, room=room, user=request.user)
    
    # Vérifier que l'utilisateur n'est PAS le créateur
    if room.created_by == request.user:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'status': 'error', 'message': 'Vous ne pouvez pas quitter votre propre réunion'}, status=400)
        messages.error(request, 'Vous ne pouvez pas quitter votre propre réunion.')
        return redirect('meet:home')
    
    # Supprimer la participation
    participant.delete()
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'status': 'success',
            'message': f'Vous avez quitté la réunion "{room.name}".'
        })
    
    messages.success(request, f'Vous avez quitté la réunion "{room.name}".')
    return redirect('meet:home')

@login_required
def delete_room(request, meeting_code):
    """Supprimer une réunion (créateur uniquement)"""
    room = get_object_or_404(Room, meeting_code=meeting_code)
    
    # Vérifier que l'utilisateur est le créateur
    if room.created_by != request.user:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'status': 'error', 'message': 'Accès refusé'}, status=403)
        messages.error(request, 'Vous n\'êtes pas autorisé à supprimer cette réunion.')
        return redirect('meet:home')
    
    if request.method == 'POST':
        room_name = room.name
        room.delete()
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'status': 'success', 
                'message': f'Réunion "{room_name}" supprimée avec succès.',
                'room_id': str(room.id)
            })
        
        messages.success(request, f'Réunion "{room_name}" supprimée avec succès.')
        return redirect('meet:home')
    
    context = {'room': room}
    return render(request, 'meet/delete_room.html', context)

@login_required
def edit_room(request, meeting_code):
    """Modifier une réunion (créateur uniquement)"""
    room = get_object_or_404(Room, meeting_code=meeting_code)
    
    # Vérifier que l'utilisateur est le créateur
    if room.created_by != request.user:
        messages.error(request, 'Vous n\'êtes pas autorisé à modifier cette réunion.')
        return redirect('meet:home')
    
    if request.method == 'POST':
        room.name = request.POST.get('room_name', room.name)
        room.description = request.POST.get('description', room.description)
        room.max_participants = int(request.POST.get('max_participants', room.max_participants))
        room.scheduled_at = request.POST.get('scheduled_at') if request.POST.get('scheduled_at') else None
        room.duration = int(request.POST.get('duration', room.duration))
        room.waiting_room_enabled = request.POST.get('waiting_room_enabled') == 'true'
        room.recording_enabled = request.POST.get('recording_enabled') == 'true'
        room.chat_enabled = request.POST.get('chat_enabled') == 'true'
        room.screen_sharing_enabled = request.POST.get('screen_sharing_enabled') == 'true'
        room.is_public = request.POST.get('is_public') == 'true'
        
        room.save()
        messages.success(request, f'Réunion "{room.name}" modifiée avec succès.')
        return redirect('meet:home')
    
    context = {'room': room}
    return render(request, 'meet/edit_room.html', context)

@login_required
@csrf_exempt
@require_http_methods(["POST"])
def update_participant_status(request, meeting_code):
    """Mettre à jour le statut d'un participant (micro, caméra)"""
    try:
        data = json.loads(request.body)
        room = get_object_or_404(Room, meeting_code=meeting_code)
        participant = get_object_or_404(Participant, room=room, user=request.user)
        
        if 'is_muted' in data:
            participant.is_muted = data['is_muted']
        if 'is_video_off' in data:
            participant.is_video_off = data['is_video_off']
        
        participant.save()
        
        return JsonResponse({'status': 'success'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)



@login_required
def invite_user(request, meeting_code):
    """Inviter un utilisateur à rejoindre une réunion"""
    if request.method == 'POST':
        room = get_object_or_404(Room, meeting_code=meeting_code)
        username = request.POST.get('username')
        
        try:
            invited_user = User.objects.get(username=username)
            
            # Vérifier si l'invitation existe déjà
            if RoomInvitation.objects.filter(room=room, invited_user=invited_user).exists():
                messages.warning(request, f'{username} a déjà été invité à cette salle.')
            else:
                # Créer l'invitation
                RoomInvitation.objects.create(
                    room=room,
                    invited_user=invited_user,
                    invited_by=request.user
                )
                messages.success(request, f'Invitation envoyée à {username}.')
        except User.DoesNotExist:
            messages.error(request, f'Utilisateur {username} non trouvé.')
    
    return redirect('meet:room', meeting_code=meeting_code)

@login_required
def accept_invitation(request, invitation_id):
    """Accepter une invitation à rejoindre une salle"""
    invitation = get_object_or_404(RoomInvitation, id=invitation_id, invited_user=request.user)
    
    if invitation.is_accepted:
        messages.warning(request, 'Cette invitation a déjà été acceptée.')
        return redirect('meet:home')
    
    # Accepter l'invitation
    invitation.is_accepted = True
    invitation.accepted_at = timezone.now()
    invitation.save()
    
    # Rediriger vers la réunion
    return redirect('meet:room', meeting_code=invitation.room.meeting_code)

@login_required
def room_list(request):
    """Liste de toutes les réunions disponibles (API)"""
    rooms = Room.objects.filter(is_active=True).values('meeting_code', 'name', 'description', 'current_participants_count', 'max_participants')
    return JsonResponse({'rooms': list(rooms)})

@login_required
def get_user_rooms(request):
    """Obtenir les réunions de l'utilisateur connecté (AJAX)"""
    # Récupérer les réunions créées par l'utilisateur
    my_rooms = Room.objects.filter(
        created_by=request.user,
        is_active=True
    ).order_by('-created_at')
    
    # Récupérer les réunions publiques (pas créées par l'utilisateur)
    public_rooms = Room.objects.filter(
        is_public=True,
        is_active=True
    ).exclude(created_by=request.user).order_by('-created_at')
    
    # Récupérer les réunions où l'utilisateur est participant (mais pas créateur)
    participant_rooms = Room.objects.filter(
        participants__user=request.user,
        participants__is_online=True,
        is_active=True
    ).exclude(created_by=request.user).distinct()
    
    # Récupérer les réunions planifiées
    scheduled_rooms = Room.objects.filter(
        is_active=True,
        scheduled_at__isnull=False
    ).filter(
        models.Q(created_by=request.user) | models.Q(is_public=True)
    ).order_by('scheduled_at')
    
    # Sérialiser les données
    def serialize_room(room):
        return {
            'id': str(room.id),
            'name': room.name,
            'description': room.description or '',
            'meeting_code': room.meeting_code,
            'current_participants_count': room.current_participants_count,
            'max_participants': room.max_participants,
            'scheduled_at': room.scheduled_at.isoformat() if room.scheduled_at else None,
            'duration': room.duration,
            'is_public': room.is_public,
            'created_by': room.created_by.username,
            'is_my_room': room.created_by == request.user,
            'is_participant': room.participants.filter(user=request.user, is_online=True).exists()
        }
    
    data = {
        'my_rooms': [serialize_room(room) for room in my_rooms],
        'public_rooms': [serialize_room(room) for room in public_rooms],
        'participant_rooms': [serialize_room(room) for room in participant_rooms],
        'scheduled_rooms': [serialize_room(room) for room in scheduled_rooms]
    }
    
    return JsonResponse(data)

@login_required
@csrf_exempt
@require_http_methods(["POST"])
def kick_participant(request, meeting_code):
    """Expulser un participant de la réunion (modérateur uniquement)"""
    try:
        room = get_object_or_404(Room, meeting_code=meeting_code, is_active=True)
        participant = get_object_or_404(Participant, room=room, user=request.user)
        
        # Vérifier que l'utilisateur est modérateur
        if not participant.is_moderator:
            return JsonResponse({'status': 'error', 'message': 'Accès refusé'}, status=403)
        
        data = json.loads(request.body)
        target_user_id = data.get('user_id')
        
        if not target_user_id:
            return JsonResponse({'status': 'error', 'message': 'ID utilisateur manquant'}, status=400)
        
        # Trouver et expulser le participant
        target_participant = get_object_or_404(Participant, room=room, user_id=target_user_id)
        target_participant.is_online = False
        target_participant.left_at = timezone.now()
        target_participant.save()
        
        # Ajouter un message système
        Message.objects.create(
            room=room,
            sender=participant,
            content=f"{target_participant.display_name} a été expulsé de la salle",
            message_type='system'
        )
        
        return JsonResponse({'status': 'success', 'message': 'Participant expulsé'})
        
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)

@login_required
@csrf_exempt
@require_http_methods(["POST"])
def mute_participant(request, meeting_code):
    """Couper le micro d'un participant (modérateur uniquement)"""
    try:
        room = get_object_or_404(Room, meeting_code=meeting_code, is_active=True)
        participant = get_object_or_404(Participant, room=room, user=request.user)
        
        # Vérifier que l'utilisateur est modérateur
        if not participant.is_moderator:
            return JsonResponse({'status': 'error', 'message': 'Accès refusé'}, status=403)
        
        data = json.loads(request.body)
        target_user_id = data.get('user_id')
        mute_state = data.get('mute', True)
        
        if not target_user_id:
            return JsonResponse({'status': 'error', 'message': 'ID utilisateur manquant'}, status=400)
        
        # Trouver et modifier le participant
        target_participant = get_object_or_404(Participant, room=room, user_id=target_user_id)
        target_participant.can_speak = not mute_state
        target_participant.is_muted = mute_state
        target_participant.save()
        
        # Ajouter un message système
        action = "coupé" if mute_state else "activé"
        Message.objects.create(
            room=room,
            sender=participant,
            content=f"Micro de {target_participant.display_name} {action}",
            message_type='system'
        )
        
        return JsonResponse({'status': 'success', 'message': f'Micro {action}'})
        
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)

@login_required
@csrf_exempt
@require_http_methods(["POST"])
def disable_video_participant(request, meeting_code):
    """Désactiver la caméra d'un participant (modérateur uniquement)"""
    try:
        room = get_object_or_404(Room, meeting_code=meeting_code, is_active=True)
        participant = get_object_or_404(Participant, room=room, user=request.user)
        
        # Vérifier que l'utilisateur est modérateur
        if not participant.is_moderator:
            return JsonResponse({'status': 'error', 'message': 'Accès refusé'}, status=403)
        
        data = json.loads(request.body)
        target_user_id = data.get('user_id')
        disable_state = data.get('disable', True)
        
        if not target_user_id:
            return JsonResponse({'status': 'error', 'message': 'ID utilisateur manquant'}, status=400)
        
        # Trouver et modifier le participant
        target_participant = get_object_or_404(Participant, room=room, user_id=target_user_id)
        target_participant.can_video = not disable_state
        target_participant.is_video_off = disable_state
        target_participant.save()
        
        # Ajouter un message système
        action = "désactivée" if disable_state else "activée"
        Message.objects.create(
            room=room,
            sender=participant,
            content=f"Caméra de {target_participant.display_name} {action}",
            message_type='system'
        )
        
        return JsonResponse({'status': 'success', 'message': f'Caméra {action}'})
        
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
