# M5-Brief 3 - Monitoring complet pour une solution IA conteneurisée

- **FastAPI** pour l'API backend
- **Streamlit** pour le frontend de démonstration
- **Prometheus** pour la collecte des métriques
- **Grafana** pour la visualisation
- **Dashboard Grafana 1860 - Node Exporter Full** pour le monitoring système
- **Uptime Kuma** pour la supervision de disponibilité de l'API
- **Discord Webhook** pour les alertes d'indisponibilité

## Arborescence

```text
monitoring-ia/
├── .env.example
├── docker-compose.yml
├── README.md
├── fastapi_app/
│   ├── Dockerfile
│   ├── main.py
│   └── requirements.txt
├── streamlit_app/
│   ├── Dockerfile
│   ├── app.py
│   └── requirements.txt
├── prometheus/
│   └── prometheus.yml
├── grafana/
│   └── provisioning/
│       ├── dashboards/
│       │   ├── dashboard.yml
│       │   └── node-exporter-full-1860.json
│       └── datasources/
│           └── datasource.yml
└── uptime-kuma/
    └── discord-webhook-example.json
```

## 1. Lancer le projet

```bash
cp .env.example .env
docker compose up -d --build
```

## 2. Services et ports

| Service | URL | Rôle |
|---|---|---|
| API FastAPI | http://localhost:8000 | Backend + endpoints `/health` et `/metrics` |
| Streamlit | http://localhost:8501 | Interface de test |
| Prometheus | http://localhost:9090 | Collecte des métriques |
| Grafana | http://localhost:3000 | Dashboarding |
| Node Exporter | http://localhost:9100/metrics | Métriques système |
| Uptime Kuma | http://localhost:3001 | Monitoring de disponibilité |

## 3. Configuration Prometheus

Prometheus scrute trois cibles :

- `prometheus:9090` pour son auto-monitoring
- `api:8000/metrics` pour les métriques de l'API
- `node-exporter:9100` pour les métriques système utilisées par le dashboard **1860**

## 4. Configuration Grafana

### Connexion

- URL : http://localhost:3000
- Identifiant par défaut : `admin`
- Mot de passe par défaut : `admin`

### Dashboard 1860

Le dashboard **Node Exporter Full (ID 1860)** est provisionné automatiquement au démarrage via :

- `grafana/provisioning/dashboards/dashboard.yml`
- `grafana/provisioning/dashboards/node-exporter-full-1860.json`

Il permet de visualiser :

- CPU
- Mémoire
- Disques
- Réseau
- Uptime machine

## 5. Configuration Uptime Kuma

1. Ouvrir http://localhost:3001
2. Créer le compte administrateur au premier lancement
3. Ajouter un monitor de type **HTTP(s)**
4. Renseigner :
   - **Name** : `FastIA API Health`
   - **URL** : `http://api:8000/health`
   - **Heartbeat Interval** : `30 seconds`
   - **Max Retries** : `2`
5. Sauvegarder

## 6. Configuration Discord Webhook dans Uptime Kuma

### Côté Discord

1. Aller dans **Paramètres du serveur**
2. Ouvrir **Intégrations**
3. Créer un **Webhook**
4. Copier l'URL générée

### Côté projet

1. Remplacer `DISCORD_WEBHOOK_URL` dans `.env`
2. Dans Uptime Kuma :
   - **Settings** > **Notifications**
   - Ajouter **Discord Webhook**
   - Coller l'URL du webhook
   - Tester la notification
3. Associer cette notification au monitor `FastIA API Health`

## 7. Vérification du bon fonctionnement

### Vérifier les métriques API

```bash
curl http://localhost:8000/metrics
```

### Vérifier le endpoint de santé

```bash
curl http://localhost:8000/health
```

### Simuler une panne

```bash
docker stop fastia_api
```

Résultat attendu :

- Uptime Kuma détecte l'indisponibilité de `/health`
- Une alerte Discord est envoyée automatiquement
- Grafana continue d'afficher les métriques système collectées avant incident
