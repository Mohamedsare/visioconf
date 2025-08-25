#!/bin/bash

# Script de déploiement automatique pour Railway
echo "🚀 Déploiement VisioConf sur Railway..."

# Vérifier que git est configuré
if ! git config --get user.name > /dev/null 2>&1; then
    echo "❌ Git n'est pas configuré. Configurez votre nom et email :"
    echo "git config --global user.name 'Votre Nom'"
    echo "git config --global user.email 'votre.email@example.com'"
    exit 1
fi

# Vérifier le statut git
if [ -n "$(git status --porcelain)" ]; then
    echo "📝 Changements détectés, commit en cours..."
    git add .
    git commit -m "🚀 Déploiement automatique - $(date)"
fi

# Push vers GitHub
echo "📤 Push vers GitHub..."
git push origin main

echo "✅ Déploiement lancé !"
echo "🔗 Vérifiez votre dashboard Railway pour suivre le déploiement"
echo "⏱️  Le déploiement prend généralement 2-5 minutes"
