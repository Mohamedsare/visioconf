#!/bin/bash

# Script de build pour Railway
echo "🚀 Démarrage du build VisioConf..."

# Installer les dépendances
echo "📦 Installation des dépendances..."
pip install -r requirements.txt

# Collecter les fichiers statiques
echo "🎨 Collecte des fichiers statiques..."
python manage.py collectstatic --noinput

# Appliquer les migrations
echo "🗄️ Application des migrations..."
python manage.py migrate

# Créer un superuser si nécessaire (optionnel)
echo "👤 Configuration terminée !"

echo "✅ Build terminé avec succès !"
