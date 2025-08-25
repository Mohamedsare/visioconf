#!/usr/bin/env python3
"""
Script de démarrage pour VisioConf
Ce script configure et démarre l'application de visioconférence
"""

import os
import sys
import subprocess
import time
from pathlib import Path

def print_banner():
    """Affiche la bannière de l'application"""
    print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║                    🎥 VisioConf 🎥                          ║
    ║              Application de Visioconférence WebRTC          ║
    ╚══════════════════════════════════════════════════════════════╝
    """)

def check_python_version():
    """Vérifie la version de Python"""
    if sys.version_info < (3, 8):
        print("❌ Erreur: Python 3.8+ est requis")
        print(f"   Version actuelle: {sys.version}")
        sys.exit(1)
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} détecté")

def check_dependencies():
    """Vérifie les dépendances requises"""
    print("\n🔍 Vérification des dépendances...")
    
    try:
        import django
        print(f"✅ Django {django.get_version()}")
    except ImportError:
        print("❌ Django non installé")
        return False
    
    try:
        import channels
        print("✅ Channels installé")
    except ImportError:
        print("❌ Channels non installé")
        return False
    
    try:
        import daphne
        print("✅ Daphne installé")
    except ImportError:
        print("❌ Daphne non installé")
        return False
    
    return True

def install_dependencies():
    """Installe les dépendances manquantes"""
    print("\n📦 Installation des dépendances...")
    
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                      check=True, capture_output=True)
        print("✅ Dépendances installées avec succès")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Erreur lors de l'installation: {e}")
        return False

def setup_database():
    """Configure la base de données"""
    print("\n🗄️  Configuration de la base de données...")
    
    try:
        # Créer les migrations
        subprocess.run([sys.executable, "manage.py", "makemigrations"], 
                      check=True, capture_output=True)
        print("✅ Migrations créées")
        
        # Appliquer les migrations
        subprocess.run([sys.executable, "manage.py", "migrate"], 
                      check=True, capture_output=True)
        print("✅ Migrations appliquées")
        
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Erreur lors de la configuration de la base: {e}")
        return False

def create_superuser():
    """Propose de créer un superutilisateur"""
    print("\n👤 Création d'un superutilisateur...")
    
    response = input("Voulez-vous créer un superutilisateur ? (o/n): ").lower()
    if response in ['o', 'oui', 'y', 'yes']:
        try:
            subprocess.run([sys.executable, "manage.py", "createsuperuser"], 
                          check=True)
            print("✅ Superutilisateur créé")
        except subprocess.CalledProcessError:
            print("⚠️  Erreur lors de la création du superutilisateur")
            print("   Vous pourrez le créer plus tard avec: python manage.py createsuperuser")

def collect_static():
    """Collecte les fichiers statiques"""
    print("\n📁 Collecte des fichiers statiques...")
    
    try:
        subprocess.run([sys.executable, "manage.py", "collectstatic", "--noinput"], 
                      check=True, capture_output=True)
        print("✅ Fichiers statiques collectés")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Erreur lors de la collecte des fichiers statiques: {e}")
        return False

def start_server():
    """Démarre le serveur de développement"""
    print("\n🚀 Démarrage du serveur...")
    print("📍 L'application sera accessible sur: http://localhost:8000")
    print("🔌 Appuyez sur Ctrl+C pour arrêter le serveur")
    print("\n" + "="*60)
    
    try:
        # Démarrer le serveur avec Daphne
        subprocess.run([sys.executable, "-m", "daphne", "-b", "0.0.0.0", "-p", "8000", "webrtc_site.asgi:application"])
    except KeyboardInterrupt:
        print("\n\n🛑 Serveur arrêté")
    except Exception as e:
        print(f"\n❌ Erreur lors du démarrage du serveur: {e}")

def main():
    """Fonction principale"""
    print_banner()
    
    # Vérifier la version de Python
    check_python_version()
    
    # Vérifier le répertoire de travail
    if not Path("manage.py").exists():
        print("❌ Erreur: Ce script doit être exécuté depuis le répertoire racine du projet")
        sys.exit(1)
    
    # Vérifier les dépendances
    if not check_dependencies():
        print("\n📦 Installation des dépendances manquantes...")
        if not install_dependencies():
            print("❌ Impossible d'installer les dépendances")
            sys.exit(1)
    
    # Configuration de la base de données
    if not setup_database():
        print("❌ Impossible de configurer la base de données")
        sys.exit(1)
    
    # Collecte des fichiers statiques
    collect_static()
    
    # Création d'un superutilisateur
    create_superuser()
    
    # Démarrer le serveur
    start_server()

if __name__ == "__main__":
    main()
