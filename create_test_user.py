#!/usr/bin/env python
"""
Script pour créer un utilisateur de test pour VisioConf
"""
import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'webrtc_site.settings')
django.setup()

from django.contrib.auth.models import User
from django.contrib.auth import authenticate

def create_test_users():
    """Crée deux utilisateurs de test pour la visioconférence"""
    users_data = [
        {
            'username': 'user1',
            'password': 'pass123',
            'email': 'user1@example.com',
            'first_name': 'John',
            'last_name': 'Doe'
        },
        {
            'username': 'user2',
            'password': 'pass123',
            'email': 'user2@example.com',
            'first_name': 'Dabre',
            'last_name': 'Sekou'
        },
        {
            'username': 'user3',
            'password': 'pass123',
            'email': 'user3@example.com',
            'first_name': 'SARE',
            'last_name': 'Kouassi'
        },
        {
            'username': 'user4',
            'password': 'pass123',
            'email': 'user4@example.com',
            'first_name': 'Ouedraogo',
            'last_name': 'Hassan'
        },
        {
            'username': 'user5',
            'password': 'pass123',
            'email': 'user5@example.com',
            'first_name': 'Kouassi',
            'last_name': 'AMADOU'
        },
    ]
    
    created_users = []
    
    for user_data in users_data:
        username = user_data['username']
        
        # Vérifier si l'utilisateur existe déjà
        if User.objects.filter(username=username).exists():
            print(f"L'utilisateur '{username}' existe déjà.")
            user = User.objects.get(username=username)
            print(f"   ID: {user.id}")
            print(f"   Nom: {user.get_full_name() or user.username}")
            print(f"   Email: {user.email}")
            created_users.append(user)
            continue
        
        # Créer l'utilisateur
        try:
            user = User.objects.create_user(
                username=username,
                email=user_data['email'],
                password=user_data['password'],
                first_name=user_data['first_name'],
                last_name=user_data['last_name']
            )
            print(f"✅ Utilisateur '{username}' créé avec succès!")
            print(f"   Nom d'utilisateur: {username}")
            print(f"   Mot de passe: {user_data['password']}")
            print(f"   Email: {user_data['email']}")
            print(f"   ID: {user.id}")
            created_users.append(user)
        except Exception as e:
            print(f"❌ Erreur lors de la création de l'utilisateur '{username}': {e}")
    
    return created_users

def test_authentication(username, password):
    """Teste l'authentification de l'utilisateur"""
    user = authenticate(username=username, password=password)
    if user:
        print(f"✅ Authentification réussie pour '{username}'")
        print(f"   Utilisateur actif: {user.is_active}")
        print(f"   Staff: {user.is_staff}")
        print(f"   Superuser: {user.is_superuser}")
        return True
    else:
        print(f"❌ Échec de l'authentification pour '{username}'")
        return False

def list_users():
    """Liste tous les utilisateurs existants"""
    users = User.objects.all()
    print(f"\n📋 Utilisateurs existants ({users.count()}):")
    for user in users:
        status = "🟢 Actif" if user.is_active else "🔴 Inactif"
        staff = "👑 Staff" if user.is_staff else "👤 Utilisateur"
        print(f"   {user.username} - {user.get_full_name()} - {status} - {staff}")

if __name__ == '__main__':
    print("🚀 Configuration de l'utilisateur de test pour VisioConf")
    print("=" * 60)
    
    # Créer les utilisateurs de test
    users = create_test_users()
    
    if users:
        print("\n🔐 Test d'authentification:")
        for user in users:
            test_authentication(user.username, 'pass123')
            
            print(f"\n📊 Informations de l'utilisateur '{user.username}':")
            print(f"   Nom complet: {user.get_full_name()}")
            print(f"   Date de création: {user.date_joined}")
            print(f"   Dernière connexion: {user.last_login or 'Jamais'}")
    
    # Lister tous les utilisateurs
    list_users()
    
    print("\n" + "=" * 60)
    print("🎯 Instructions de test pour 2 personnes:")
    print("1. Lancez l'application: python manage.py runserver")
    print("2. Test avec 2 navigateurs/onglets différents:")
    print("\n   👤 PERSONNE 1 (Créateur):")
    print("   - Allez sur: http://127.0.0.1:8000")
    print("   - Connectez-vous avec: user1 / pass123")
    print("   - Créez une salle (ex: 'COURS ALGO')")
    print("\n   👤 PERSONNE 2 (Participant):")
    print("   - Allez sur: http://127.0.0.1:8000 (nouvel onglet)")
    print("   - Connectez-vous avec: user2 / pass123")
    print("   - Utilisez 'Rejoindre une salle' avec le nom exact")
    print("   - Ou cliquez sur la salle dans 'Salles disponibles'")
