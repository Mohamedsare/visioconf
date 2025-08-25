# meet/consumers.py
import json
import asyncio
from channels.generic.websocket import AsyncJsonWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth.models import AnonymousUser
from .models import Room, Participant, Message

class MeetConsumer(AsyncJsonWebsocketConsumer):
    """Consumer WebSocket pour la gestion des visioconférences"""
    
    async def connect(self):
        """Connexion d'un participant à une réunion"""
        self.meeting_code = self.scope['url_route']['kwargs']['meeting_code']
        self.user = self.scope['user']
        
        # Vérifier que l'utilisateur est authentifié
        if isinstance(self.user, AnonymousUser):
            await self.close()
            return
        
        # Vérifier que la salle existe et est active
        room = await self.get_room()
        if not room or not room.is_active:
            await self.close()
            return
        
        # Vérifier que l'utilisateur peut rejoindre la salle
        if not await self.can_join_room(room):
            await self.close()
            return
        
        # Créer ou récupérer le participant
        self.participant = await self.get_or_create_participant(room)
        
        # Ajouter au groupe de la réunion
        self.group_name = f"meet_{self.meeting_code}"
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        
        # Accepter la connexion
        await self.accept()
        
        # Notifier les autres participants
        await self.channel_layer.group_send(
            self.group_name,
            {
                'type': 'meet.participant_joined',
                'participant_id': str(self.participant.id),
                'display_name': self.participant.display_name,
                'user_id': self.user.id,
            }
        )
        
        # Envoyer la liste des participants actuels
        participants = await self.get_room_participants(room)
        await self.send_json({
            'type': 'participants_list',
            'participants': participants,
            'room_info': {
                'name': room.name,
                'description': room.description,
                'max_participants': room.max_participants,
                'current_count': len(participants)
            }
        })

    async def disconnect(self, close_code):
        """Déconnexion d'un participant"""
        if hasattr(self, 'participant'):
            # Marquer le participant comme déconnecté
            await self.mark_participant_offline()
            
            # Notifier les autres participants
            await self.channel_layer.group_send(
                self.group_name,
                {
                    'type': 'meet.participant_left',
                    'participant_id': str(self.participant.id),
                    'display_name': self.participant.display_name,
                    'user_id': self.user.id,
                }
            )
            
            # Retirer du groupe
            await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive_json(self, content, **kwargs):
        """Réception d'un message JSON du client"""
        message_type = content.get('type')
        
        if message_type == 'webrtc_offer':
            await self.handle_webrtc_offer(content)
        elif message_type == 'webrtc_answer':
            await self.handle_webrtc_answer(content)
        elif message_type == 'ice_candidate':
            await self.handle_ice_candidate(content)
        elif message_type == 'chat_message':
            await self.handle_chat_message(content)
        elif message_type == 'participant_status':
            await self.handle_participant_status(content)
        elif message_type == 'ping':
            await self.send_json({'type': 'pong'})

    async def handle_webrtc_offer(self, content):
        """Gestion d'une offre WebRTC"""
        target_user_id = content.get('target_user_id')
        offer = content.get('offer')
        
        if target_user_id and offer:
            await self.channel_layer.group_send(
                self.group_name,
                {
                    'type': 'meet.webrtc_offer',
                    'from_user_id': self.user.id,
                    'from_participant_id': str(self.participant.id),
                    'target_user_id': target_user_id,
                    'offer': offer,
                }
            )

    async def handle_webrtc_answer(self, content):
        """Gestion d'une réponse WebRTC"""
        target_user_id = content.get('target_user_id')
        answer = content.get('answer')
        
        if target_user_id and answer:
            await self.channel_layer.group_send(
                self.group_name,
                {
                    'type': 'meet.webrtc_answer',
                    'from_user_id': self.user.id,
                    'from_participant_id': str(self.participant.id),
                    'target_user_id': target_user_id,
                    'answer': answer,
                }
            )

    async def handle_ice_candidate(self, content):
        """Gestion d'un candidat ICE"""
        target_user_id = content.get('target_user_id')
        candidate = content.get('candidate')
        
        if target_user_id and candidate:
            await self.channel_layer.group_send(
                self.group_name,
                {
                    'type': 'meet.ice_candidate',
                    'from_user_id': self.user.id,
                    'from_participant_id': str(self.participant.id),
                    'target_user_id': target_user_id,
                    'candidate': candidate,
                }
            )

    async def handle_chat_message(self, content):
        """Gestion d'un message de chat - INSTANTANÉ ET ASYNCHRONE"""
        message_text = content.get('message', '').strip()
        
        if message_text:
            # Diffuser le message INSTANTANÉMENT à tous les participants
            await self.channel_layer.group_send(
                self.group_name,
                {
                    'type': 'meet.chat_message',
                    'participant_id': str(self.participant.id),
                    'display_name': self.participant.display_name,
                    'user_id': self.user.id,
                    'message': message_text,
                    'timestamp': content.get('timestamp'),
                    'is_own_message': False,  # Pour les autres participants
                }
            )
            
            # Envoyer confirmation au sender (pour éviter la double sauvegarde)
            await self.send_json({
                'type': 'chat_message_sent',
                'message': message_text,
                'timestamp': content.get('timestamp'),
                'is_own_message': True,
            })
            
            # Sauvegarder le message en base de manière asynchrone (non-bloquant)
            asyncio.create_task(self.save_chat_message_async(message_text))

    async def handle_participant_status(self, content):
        """Gestion du changement de statut d'un participant"""
        is_muted = content.get('is_muted')
        is_video_off = content.get('is_video_off')
        
        if is_muted is not None:
            await self.update_participant_muted(is_muted)
        if is_video_off is not None:
            await self.update_participant_video_off(is_video_off)
        
        # Notifier les autres participants
        await self.channel_layer.group_send(
            self.group_name,
            {
                'type': 'meet.participant_status_changed',
                'participant_id': str(self.participant.id),
                'display_name': self.participant.display_name,
                'is_muted': is_muted if is_muted is not None else self.participant.is_muted,
                'is_video_off': is_video_off if is_video_off is not None else self.participant.is_video_off,
            }
        )

    # Méthodes de diffusion des messages
    async def meet_participant_joined(self, event):
        """Un participant a rejoint la salle"""
        await self.send_json({
            'type': 'participant_joined',
            'participant_id': event['participant_id'],
            'display_name': event['display_name'],
            'user_id': event['user_id'],
        })

    async def meet_participant_left(self, event):
        """Un participant a quitté la salle"""
        await self.send_json({
            'type': 'participant_left',
            'participant_id': event['participant_id'],
            'display_name': event['display_name'],
            'user_id': event['user_id'],
        })

    async def meet_webrtc_offer(self, event):
        """Réception d'une offre WebRTC"""
        if event['target_user_id'] == self.user.id:
            await self.send_json({
                'type': 'webrtc_offer',
                'from_user_id': event['from_user_id'],
                'from_participant_id': event['from_participant_id'],
                'offer': event['offer'],
            })

    async def meet_webrtc_answer(self, event):
        """Réception d'une réponse WebRTC"""
        if event['target_user_id'] == self.user.id:
            await self.send_json({
                'type': 'webrtc_answer',
                'from_user_id': event['from_user_id'],
                'from_participant_id': event['from_participant_id'],
                'answer': event['answer'],
            })

    async def meet_ice_candidate(self, event):
        """Réception d'un candidat ICE"""
        if event['target_user_id'] == self.user.id:
            await self.send_json({
                'type': 'ice_candidate',
                'from_user_id': event['from_user_id'],
                'from_participant_id': event['from_participant_id'],
                'candidate': event['candidate'],
            })

    async def meet_chat_message(self, event):
        """Réception d'un message de chat"""
        await self.send_json({
            'type': 'chat_message',
            'participant_id': event['participant_id'],
            'display_name': event['display_name'],
            'user_id': event['user_id'],
            'message': event['message'],
            'timestamp': event['timestamp'],
        })

    async def meet_participant_status_changed(self, event):
        """Le statut d'un participant a changé"""
        await self.send_json({
            'type': 'participant_status_changed',
            'participant_id': event['participant_id'],
            'display_name': event['display_name'],
            'is_muted': event['is_muted'],
            'is_video_off': event['is_video_off'],
        })

    # Méthodes de base de données
    @database_sync_to_async
    def get_room(self):
        """Récupérer une réunion par son code"""
        try:
            return Room.objects.get(meeting_code=self.meeting_code)
        except Room.DoesNotExist:
            return None

    @database_sync_to_async
    def can_join_room(self, room):
        """Vérifier si l'utilisateur peut rejoindre la salle"""
        return room.can_join()

    @database_sync_to_async
    def get_or_create_participant(self, room):
        """Créer ou récupérer un participant"""
        participant, created = Participant.objects.get_or_create(
            room=room,
            user=self.user,
            defaults={
                'display_name': self.user.get_full_name() or self.user.username,
                'is_online': True
            }
        )
        
        if not created:
            participant.is_online = True
            participant.save()
        
        return participant

    @database_sync_to_async
    def get_room_participants(self, room):
        """Récupérer la liste des participants en ligne"""
        participants = room.participants.filter(is_online=True)
        return [
            {
                'id': str(p.id),
                'display_name': p.display_name,
                'user_id': p.user.id,
                'is_muted': p.is_muted,
                'is_video_off': p.is_video_off,
            }
            for p in participants
        ]

    @database_sync_to_async
    def mark_participant_offline(self):
        """Marquer un participant comme déconnecté"""
        self.participant.is_online = False
        self.participant.save()

    @database_sync_to_async
    def save_chat_message(self, message_text):
        """Sauvegarder un message de chat"""
        Message.objects.create(
            room=self.participant.room,
            sender=self.participant,
            content=message_text,
            message_type='chat'
        )

    async def save_chat_message_async(self, message_text):
        """Sauvegarder un message de chat de manière asynchrone (non-bloquant)"""
        try:
            await self.save_chat_message(message_text)
        except Exception as e:
            print(f"Erreur sauvegarde message: {e}")
            # En cas d'erreur, on continue sans bloquer le chat

    @database_sync_to_async
    def update_participant_muted(self, is_muted):
        """Mettre à jour le statut micro d'un participant"""
        self.participant.is_muted = is_muted
        self.participant.save()

    @database_sync_to_async
    def update_participant_video_off(self, is_video_off):
        """Mettre à jour le statut caméra d'un participant"""
        self.participant.is_video_off = is_video_off
        self.participant.save()
