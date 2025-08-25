#!/usr/bin/env python
"""
Script pour générer des codes de réunion pour les salles existantes
"""
import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'webrtc_site.settings')
django.setup()

from meet.models import Room
import random
import string

def generate_meeting_code():
    """Génère un code de réunion unique de 6 caractères"""
    while True:
        code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
        if not Room.objects.filter(meeting_code=code).exists():
            return code

def main():
    """Fonction principale"""
    print("🚀 Génération des codes de réunion pour les salles existantes")
    print("=" * 60)
    
    # Récupérer toutes les salles sans code
    rooms_without_code = Room.objects.filter(meeting_code__isnull=True)
    
    if not rooms_without_code.exists():
        print("✅ Toutes les salles ont déjà un code de réunion !")
        return
    
    print(f"📋 {rooms_without_code.count()} salle(s) à traiter")
    print()
    
    for room in rooms_without_code:
        # Générer un code unique
        meeting_code = generate_meeting_code()
        
        # Mettre à jour la salle
        room.meeting_code = meeting_code
        room.save()
        
        print(f"🏠 Salle: {room.name}")
        print(f"   Code: {meeting_code}")
        print(f"   URL: http://127.0.0.1:8000/meet/{meeting_code}/")
        print()
    
    print("🎉 Génération terminée avec succès !")
    print()
    print("📝 Prochaines étapes:")
    print("   1. Redémarrer le serveur Django")
    print("   2. Tester la création de nouvelles réunions")
    print("   3. Tester la connexion avec les codes")

if __name__ == '__main__':
    main()
