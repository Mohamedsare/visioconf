from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import uuid

class Room(models.Model):
    """Modèle pour représenter une salle de visioconférence style Google Meet"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    meeting_code = models.CharField(max_length=6, unique=True, null=True, blank=True, verbose_name="Code de réunion")
    name = models.CharField(max_length=100, verbose_name="Nom de la réunion")
    description = models.TextField(blank=True, verbose_name="Description")
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Créé par")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Créé le")
    scheduled_at = models.DateTimeField(null=True, blank=True, verbose_name="Planifiée pour")
    duration = models.PositiveIntegerField(default=60, verbose_name="Durée (minutes)")
    is_active = models.BooleanField(default=True, verbose_name="Réunion active")
    is_public = models.BooleanField(default=False, verbose_name="Réunion publique")
    max_participants = models.PositiveIntegerField(default=5000, verbose_name="Nombre max de participants")
    waiting_room_enabled = models.BooleanField(default=True, verbose_name="Salle d'attente activée")
    recording_enabled = models.BooleanField(default=True, verbose_name="Enregistrement autorisé")
    chat_enabled = models.BooleanField(default=True, verbose_name="Chat activé")
    screen_sharing_enabled = models.BooleanField(default=True, verbose_name="Partage d'écran activé")
    
    class Meta:
        verbose_name = "Salle"
        verbose_name_plural = "Salles"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} ({self.participants.count()} participants)"
    
    @property
    def current_participants_count(self):
        """Retourne le nombre actuel de participants"""
        return self.participants.filter(is_online=True).count()
    
    def can_join(self):
        """Vérifie si la salle peut accepter de nouveaux participants"""
        return self.is_active and self.current_participants_count < self.max_participants
    
    def save(self, *args, **kwargs):
        """Génère automatiquement un code de réunion unique"""
        if not self.meeting_code:
            self.meeting_code = self.generate_meeting_code()
        super().save(*args, **kwargs)
    
    def generate_meeting_code(self):
        """Génère un code de réunion unique de 6 caractères"""
        import random
        import string
        
        while True:
            code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
            if not Room.objects.filter(meeting_code=code).exists():
                return code
    
    @property
    def meeting_url(self):
        """Retourne l'URL complète de la réunion"""
        from django.conf import settings
        return f"{settings.SITE_URL}/meet/{self.meeting_code}/"
    
    @property
    def is_scheduled(self):
        """Vérifie si la réunion est planifiée"""
        return self.scheduled_at is not None
    
    @property
    def is_ongoing(self):
        """Vérifie si la réunion est en cours"""
        if not self.scheduled_at:
            return self.is_active
        now = timezone.now()
        end_time = self.scheduled_at + timezone.timedelta(minutes=self.duration)
        return self.scheduled_at <= now <= end_time

class Participant(models.Model):
    """Modèle pour représenter un participant dans une salle"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='participants', verbose_name="Salle")
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Utilisateur")
    display_name = models.CharField(max_length=100, verbose_name="Nom d'affichage")
    is_online = models.BooleanField(default=False, verbose_name="En ligne")
    joined_at = models.DateTimeField(auto_now_add=True, verbose_name="Rejoint le")
    left_at = models.DateTimeField(null=True, blank=True, verbose_name="Quitté le")
    is_muted = models.BooleanField(default=False, verbose_name="Micro coupé")
    is_video_off = models.BooleanField(default=False, verbose_name="Caméra éteinte")
    is_moderator = models.BooleanField(default=False, verbose_name="Modérateur")
    can_speak = models.BooleanField(default=True, verbose_name="Peut parler")
    can_video = models.BooleanField(default=True, verbose_name="Peut utiliser la vidéo")
    is_in_waiting_room = models.BooleanField(default=True, verbose_name="En salle d'attente")
    joined_at = models.DateTimeField(auto_now_add=True, verbose_name="Rejoint le")
    approved_at = models.DateTimeField(null=True, blank=True, verbose_name="Approuvé le")
    device_info = models.JSONField(default=dict, blank=True, verbose_name="Informations appareil")
    connection_quality = models.CharField(
        max_length=20,
        choices=[
            ('excellent', 'Excellent'),
            ('good', 'Bon'),
            ('fair', 'Moyen'),
            ('poor', 'Mauvais'),
        ],
        default='good',
        verbose_name="Qualité de connexion"
    )
    
    class Meta:
        verbose_name = "Participant"
        verbose_name_plural = "Participants"
        unique_together = ['room', 'user']
        ordering = ['joined_at']
    
    def __str__(self):
        return f"{self.display_name} dans {self.room.name}"
    
    def leave_room(self):
        """Marque le participant comme ayant quitté la salle"""
        self.is_online = False
        self.left_at = timezone.now()
        self.save()

class Message(models.Model):
    """Modèle pour représenter un message dans le chat d'une salle"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='messages', verbose_name="Salle")
    sender = models.ForeignKey(Participant, on_delete=models.CASCADE, verbose_name="Expéditeur")
    content = models.TextField(verbose_name="Contenu")
    message_type = models.CharField(
        max_length=20,
        choices=[
            ('chat', 'Message chat'),
            ('system', 'Message système'),
            ('notification', 'Notification'),
        ],
        default='chat',
        verbose_name="Type de message"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Créé le")
    
    class Meta:
        verbose_name = "Message"
        verbose_name_plural = "Messages"
        ordering = ['created_at']
    
    def __str__(self):
        return f"{self.sender.display_name}: {self.content[:50]}..."

class RoomInvitation(models.Model):
    """Modèle pour gérer les invitations aux salles"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    room = models.ForeignKey(Room, on_delete=models.CASCADE, verbose_name="Salle")
    invited_user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Utilisateur invité")
    invited_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_invitations', verbose_name="Invité par")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Créé le")
    accepted_at = models.DateTimeField(null=True, blank=True, verbose_name="Accepté le")
    is_accepted = models.BooleanField(default=False, verbose_name="Accepté")
    
    class Meta:
        verbose_name = "Invitation"
        verbose_name_plural = "Invitations"
        unique_together = ['room', 'invited_user']
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Invitation de {self.invited_by.username} à {self.invited_user.username} pour {self.room.name}"
