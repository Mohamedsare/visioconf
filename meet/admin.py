from django.contrib import admin
from .models import Room, Participant, Message, RoomInvitation

@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    """Administration des salles de visioconférence"""
    list_display = ['name', 'created_by', 'created_at', 'is_active', 'current_participants_count', 'max_participants']
    list_filter = ['is_active', 'created_at', 'max_participants']
    search_fields = ['name', 'description', 'created_by__username']
    readonly_fields = ['id', 'created_at', 'current_participants_count']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Informations de base', {
            'fields': ('name', 'description', 'created_by')
        }),
        ('Configuration', {
            'fields': ('max_participants', 'is_active')
        }),
        ('Informations système', {
            'fields': ('id', 'created_at'),
            'classes': ('collapse',)
        }),
    )

@admin.register(Participant)
class ParticipantAdmin(admin.ModelAdmin):
    """Administration des participants"""
    list_display = ['display_name', 'room', 'user', 'is_online', 'joined_at', 'is_muted', 'is_video_off']
    list_filter = ['is_online', 'is_muted', 'is_video_off', 'joined_at', 'room']
    search_fields = ['display_name', 'user__username', 'room__name']
    readonly_fields = ['id', 'joined_at', 'left_at']
    ordering = ['-joined_at']
    
    fieldsets = (
        ('Informations de base', {
            'fields': ('display_name', 'room', 'user')
        }),
        ('Statut', {
            'fields': ('is_online', 'is_muted', 'is_video_off')
        }),
        ('Horodatage', {
            'fields': ('joined_at', 'left_at'),
            'classes': ('collapse',)
        }),
    )

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    """Administration des messages"""
    list_display = ['sender', 'room', 'message_type', 'content_preview', 'created_at']
    list_filter = ['message_type', 'created_at', 'room']
    search_fields = ['content', 'sender__display_name', 'room__name']
    readonly_fields = ['id', 'created_at']
    ordering = ['-created_at']
    
    def content_preview(self, obj):
        """Aperçu du contenu du message"""
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Aperçu du contenu'
    
    fieldsets = (
        ('Contenu', {
            'fields': ('content', 'message_type')
        }),
        ('Métadonnées', {
            'fields': ('room', 'sender')
        }),
        ('Informations système', {
            'fields': ('id', 'created_at'),
            'classes': ('collapse',)
        }),
    )

@admin.register(RoomInvitation)
class RoomInvitationAdmin(admin.ModelAdmin):
    """Administration des invitations"""
    list_display = ['room', 'invited_user', 'invited_by', 'created_at', 'is_accepted']
    list_filter = ['is_accepted', 'created_at', 'room']
    search_fields = ['room__name', 'invited_user__username', 'invited_by__username']
    readonly_fields = ['id', 'created_at', 'accepted_at']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Invitation', {
            'fields': ('room', 'invited_user', 'invited_by')
        }),
        ('Statut', {
            'fields': ('is_accepted', 'accepted_at')
        }),
        ('Informations système', {
            'fields': ('id', 'created_at'),
            'classes': ('collapse',)
        }),
    )
