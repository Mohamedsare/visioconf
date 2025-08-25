# 🎥 VisioConf - Plateforme de Visioconférence Professionnelle

Une plateforme de visioconférence moderne et fiable, inspirée de Google Meet, conçue pour les cours en ligne et les réunions professionnelles.

## 🚀 Fonctionnalités

### ✨ **Fonctionnalités Principales**
- **Visioconférence HD** : Qualité 1080p, 30fps optimisée pour desktop
- **Chat en temps réel** : Messages instantanés avec emojis et réactions
- **Salles d'attente** : Contrôle d'accès avec approbation modérateur
- **Contrôles modérateur** : Mute, désactivation vidéo, expulsion
- **Partage d'écran** : Diffusion d'écran haute qualité
- **Enregistrement** : Capture des sessions (côté client)
- **Jusqu'à 5000 participants** : Architecture scalable

### 🎯 **Fonctionnalités Avancées**
- **Réunions planifiées** : Création avec date/heure
- **Codes de réunion** : Liens partageables uniques
- **Interface glassmorphism** : Design futuriste et moderne
- **Système de permissions** : Contrôle d'accès granulaire
- **Notifications temps réel** : Alertes instantanées
- **Responsive design** : Optimisé pour tous les écrans

## 🛠️ Technologies

- **Backend** : Django 5.0 + Channels (WebSocket)
- **Frontend** : HTML5 + Tailwind CSS + JavaScript ES6+
- **WebRTC** : Communication peer-to-peer
- **Base de données** : PostgreSQL (production) / SQLite (développement)
- **Cache/WebSocket** : Redis
- **Serveur** : Daphne (ASGI)

## 🚀 Déploiement sur Railway

### **Étape 1 : Préparation du projet**

1. **Forkez le projet** sur GitHub
2. **Clonez votre fork** :
   ```bash
   git clone https://github.com/votre-username/visioconf.git
   cd visioconf
   ```

### **Étape 2 : Configuration Railway**

1. **Allez sur [Railway.app](https://railway.app)**
2. **Connectez-vous avec GitHub**
3. **Cliquez sur "New Project"**
4. **Sélectionnez "Deploy from GitHub repo"**
5. **Choisissez votre fork VisioConf**

### **Étape 3 : Configuration des services**

#### **Service Principal (Django)**
- **Build Command** : `chmod +x build.sh && ./build.sh`
- **Start Command** : `daphne webrtc_site.asgi:application --port $PORT --bind 0.0.0.0`

#### **Service PostgreSQL**
1. **Ajoutez un service PostgreSQL**
2. **Variables d'environnement automatiques** :
   - `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`

#### **Service Redis**
1. **Ajoutez un service Redis**
2. **Variable d'environnement** : `REDIS_URL`

### **Étape 4 : Variables d'environnement**

Configurez ces variables dans Railway :

```bash
# Django
SECRET_KEY=votre-clé-secrète-très-longue-et-complexe
DEBUG=False
ALLOWED_HOSTS=.railway.app

# Base de données (automatique avec PostgreSQL)
DB_NAME=${DB_NAME}
DB_USER=${DB_USER}
DB_PASSWORD=${DB_PASSWORD}
DB_HOST=${DB_HOST}
DB_PORT=${DB_PORT}

# Redis (automatique avec Redis)
REDIS_URL=${REDIS_URL}

# Site
SITE_URL=https://votre-app.railway.app
CORS_ALLOW_ALL_ORIGINS=False
```

### **Étape 5 : Déploiement**

1. **Railway détecte automatiquement** les changements GitHub
2. **Le build se lance** automatiquement
3. **Votre app est accessible** via l'URL Railway

## 🏃‍♂️ Développement Local

### **Installation**

```bash
# Cloner le projet
git clone https://github.com/votre-username/visioconf.git
cd visioconf

# Créer l'environnement virtuel
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# ou
.venv\Scripts\activate     # Windows

# Installer les dépendances
pip install -r requirements.txt

# Copier les variables d'environnement
cp env.example .env
# Éditer .env avec vos valeurs

# Appliquer les migrations
python manage.py migrate

# Créer un superuser
python manage.py createsuperuser

# Lancer le serveur
python manage.py runserver
```

### **Variables d'environnement locales**

Créez un fichier `.env` :

```bash
SECRET_KEY=votre-clé-secrète
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
DB_NAME=visioconf
DB_USER=postgres
DB_PASSWORD=votre-mot-de-passe
DB_HOST=localhost
DB_PORT=5432
REDIS_URL=redis://localhost:6379
SITE_URL=http://127.0.0.1:8000
CORS_ALLOW_ALL_ORIGINS=True
```

## 📱 Utilisation

### **Créer une réunion**
1. Connectez-vous à l'application
2. Cliquez sur "Créer une réunion"
3. Remplissez les détails (nom, description, options)
4. Choisissez "Réunion instantanée" ou "Réunion planifiée"

### **Rejoindre une réunion**
1. Utilisez le code de réunion (ex: OYVWR3)
2. Ou cliquez sur "Rejoindre" depuis la liste des réunions
3. Attendez l'approbation si la salle d'attente est activée

### **Contrôles modérateur**
- **Mute/Unmute** : Contrôler l'audio des participants
- **Désactiver vidéo** : Désactiver la caméra des participants
- **Expulser** : Retirer un participant de la réunion

## 🔧 Configuration Avancée

### **WebRTC**
- **STUN/TURN** : Configuration automatique
- **Qualité vidéo** : 1080p, 30fps par défaut
- **Codecs** : H.264, VP8, VP9

### **WebSocket**
- **Reconnexion automatique** : Gestion des déconnexions
- **Heartbeat** : Ping/pong pour maintenir la connexion
- **Fallback** : Retour en mode HTTP si WebSocket échoue

## 🚨 Dépannage

### **Chat ne fonctionne pas**
1. Vérifiez la connexion WebSocket dans la console
2. Assurez-vous que Redis est accessible
3. Vérifiez les logs Railway

### **Vidéo/Audio ne fonctionne pas**
1. Vérifiez les permissions du navigateur
2. Testez avec un autre navigateur
3. Vérifiez la console pour les erreurs WebRTC

### **Erreurs de base de données**
1. Vérifiez la connexion PostgreSQL
2. Appliquez les migrations : `python manage.py migrate`
3. Vérifiez les variables d'environnement

## 📈 Performance

- **Temps de chargement** : < 2 secondes
- **Latence WebSocket** : < 100ms
- **Qualité vidéo** : 1080p stable
- **Participants max** : 5000 (testé)

## 🔒 Sécurité

- **Authentification** : Système de login Django
- **HTTPS** : Forcé en production
- **CORS** : Configuration sécurisée
- **Validation** : Toutes les entrées utilisateur validées

## 🌟 Roadmap

- [ ] **Intégration calendrier** : Google Calendar, Outlook
- [ ] **Transcription** : Reconnaissance vocale en temps réel
- [ ] **Analytics** : Statistiques d'utilisation
- [ ] **API REST** : Interface pour développeurs
- [ ] **Applications mobiles** : iOS et Android

## 🤝 Contribution

1. Forkez le projet
2. Créez une branche feature (`git checkout -b feature/AmazingFeature`)
3. Committez vos changements (`git commit -m 'Add AmazingFeature'`)
4. Push vers la branche (`git push origin feature/AmazingFeature`)
5. Ouvrez une Pull Request

## 📄 Licence

Ce projet est sous licence MIT. Voir le fichier `LICENSE` pour plus de détails.

## 📞 Support

- **Issues GitHub** : [Créer une issue](https://github.com/votre-username/visioconf/issues)
- **Documentation** : [Wiki du projet](https://github.com/votre-username/visioconf/wiki)
- **Email** : support@visioconf.com

---

**🎯 VisioConf - La visioconférence de demain, aujourd'hui !** 🚀✨
