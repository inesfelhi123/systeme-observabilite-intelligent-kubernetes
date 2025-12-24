# Système d'Observabilité Intelligent pour Microservices Kubernetes

Un pipeline complet d'analyse intelligente des logs pour microservices Kubernetes avec analyse automatisée des erreurs par IA.

## 📋 Table des Matières

- [Vue d'Ensemble](#vue-densemble)
- [Fonctionnalités](#fonctionnalités)
- [Architecture](#architecture)
- [Technologies](#technologies)
- [Prérequis](#prérequis)
- [Installation](#installation)
- [Configuration](#configuration)
- [Utilisation](#utilisation)
- [Structure du Projet](#structure-du-projet)
- [Composants](#composants)
- [Surveillance et Visualisation](#surveillance-et-visualisation)
- [Dépannage](#dépannage)
- [Contribution](#contribution)
- [Licence](#licence)

## 🎯 Vue d'Ensemble

Ce projet implémente un système d'observabilité intelligent conçu pour les microservices fonctionnant sur Kubernetes. Il centralise les logs d'erreurs, les analyse automatiquement à l'aide de modèles d'IA (Ollama/OpenRouter), et fournit des informations exploitables via des tableaux de bord Grafana.

Le système répond aux défis clés des environnements de microservices distribués :
- Volume élevé de logs sur plusieurs services
- Corrélation complexe des erreurs et analyse des causes racines
- Visibilité limitée du comportement du système
- Temps de détection et de résolution des erreurs lents

## ✨ Fonctionnalités

- **Collecte Automatique des Logs** : Instrumentation OpenTelemetry avec OTEL Operator
- **Gestion Centralisée des Logs** : Apache Kafka pour un streaming fiable des logs
- **Analyse Intelligente** : Analyse des erreurs par IA utilisant des LLMs (Ollama/OpenRouter)
- **Visualisation en Temps Réel** : Tableaux de bord Grafana avec intégration Loki
- **Architecture Évolutive** : Déploiement natif Kubernetes avec scaling horizontal
- **Observabilité Complète** : Logs, métriques et traces unifiés (stack LGTM)
- **Suggestions Automatisées** : Identification des causes racines et recommandations de remédiation

## 🏗️ Architecture

Le système suit une architecture de pipeline modulaire :

1. Les **Microservices** génèrent des logs d'application via l'Agent OpenTelemetry
2. Le **Collecteur Principal** reçoit tous les logs, les envoie à Loki et filtre les logs d'erreur
3. **kafka-logs-gateway** agit comme producteur Kafka, publiant les logs d'erreur sur `logs-topic`
4. Le **Cluster Kafka** centralise et distribue les logs d'erreur pour traitement
5. Le **Composant IA** consomme les logs, les analyse avec des LLMs et génère des suggestions
6. Le **Collecteur de Logs IA** reçoit les logs enrichis du composant IA et les envoie à Loki
7. **Grafana** fournit une visualisation unifiée des logs et des suggestions générées par l'IA
```
![Architecture du projet](architecture.png)
```

## 🛠️ Technologies

### Stack Principal
- **Kubernetes** - Orchestration de conteneurs
- **Minikube** - Cluster Kubernetes local
- **Docker** - Plateforme de conteneurisation
- **OpenTelemetry** - Framework d'observabilité
- **OTEL Operator** - Instrumentation automatique

### Pipeline de Données
- **Apache Kafka** - Plateforme de streaming distribué
- **Zookeeper** - Coordination du cluster Kafka
- **FastAPI** - Framework web Python pour les services

### Stack d'Observabilité (OTEL-LGTM)
- **Loki** - Système d'agrégation de logs
- **Grafana** - Visualisation et tableaux de bord
- **Tempo** - Backend de traçage distribué
- **Prometheus** - Collecte de métriques

### IA/ML
- **Ollama** - Exécution locale de LLM
- **OpenRouter** - Accès cloud aux LLM

## 📦 Prérequis

- **Minikube** (v1.30+)
- **kubectl** (v1.27+)
- **Docker** (v20.10+)
- **Helm** (v3.12+) - optionnel mais recommandé
- **Python** (v3.9+) - pour le composant IA
- **Ollama** (dernière version) - si utilisation d'un LLM local
- Minimum 8 Go de RAM et 4 cœurs CPU pour Minikube

## 🚀 Installation

### 1. Démarrer le Cluster Minikube
```bash
# Démarrer Minikube avec des ressources suffisantes
minikube start --cpus=4 --memory=8192 --driver=docker

# Activer les addons nécessaires
minikube addons enable metrics-server
```

### 2. Créer les Espaces de Noms
```bash
kubectl create namespace microservices
kubectl create namespace monitoring
kubectl create namespace kafka
```

### 3. Déployer OTEL Operator
```bash
# Installer cert-manager (requis pour OTEL Operator)
kubectl apply -f https://github.com/cert-manager/cert-manager/releases/download/v1.13.0/cert-manager.yaml

# Attendre que cert-manager soit prêt
kubectl wait --for=condition=ready pod -l app.kubernetes.io/instance=cert-manager -n cert-manager --timeout=300s

# Installer OTEL Operator
kubectl apply -f https://github.com/open-telemetry/opentelemetry-operator/releases/latest/download/opentelemetry-operator.yaml
```

### 4. Déployer les Composants OpenTelemetry
```bash
cd OPTelemetry
kubectl apply -f collector_principal.yaml
kubectl apply -f collector_ai.yaml
kubectl apply -f instrumentation.yaml
```

### 5. Déployer Kafka et Zookeeper
```bash
kubectl apply -f kafka-zookeeper-deployment.yaml -n kafka
kubectl apply -f kafka-service.yaml -n kafka

# Attendre que Kafka soit prêt
kubectl wait --for=condition=ready pod -l app=kafka -n kafka --timeout=300s
```

### 6. Déployer la Stack OTEL-LGTM
```bash
cd OpTelemetryBackend
kubectl apply -f otel-lgtm-deployment.yaml -n monitoring
kubectl apply -f otel-lgtm-service.yaml -n monitoring
```

### 7. Déployer kafka-logs-gateway
```bash
cd kafka-log-gateway
docker build -t kafka-logs-gateway:latest .
kubectl apply -f deployment.yaml -n microservices
```

### 8. Déployer le Composant IA
```bash
cd ai-component

# Configurer votre fournisseur IA (Ollama ou OpenRouter)
# Éditer config.yaml avec vos paramètres

docker build -t ai-component:latest .
kubectl apply -f deployment.yaml -n microservices
```

### 9. Déployer les Microservices de Démo
```bash
cd microservices-demo
kubectl apply -f deployment.yaml -n microservices
```

## ⚙️ Configuration

### Configuration du Collecteur OpenTelemetry

La configuration du collecteur principal (`collector_principal.yaml`) inclut :
- Réception des logs des microservices
- Filtrage des logs pour les niveaux d'erreur
- Export vers Loki et kafka-logs-gateway

### Configuration Kafka

Paramètres clés dans le déploiement Kafka :
- Topic : `logs-topic`
- Partitions : 3 (configurable)
- Facteur de réplication : 1 (ajuster pour la production)

### Configuration du Composant IA

Configurer dans `ai-component/config.yaml` :
```yaml
ai_provider: "ollama"  # ou "openrouter"
ollama:
  base_url: "http://localhost:11434"
  model: "llama2"
openrouter:
  api_key: "votre-clé-api"
  model: "anthropic/claude-3-sonnet"
kafka:
  bootstrap_servers: "kafka-service.kafka.svc.cluster.local:9092"
  topic: "logs-topic"
  group_id: "ai-consumer-group"
```

### Configuration Grafana

Accéder au tableau de bord Grafana :
```bash
kubectl port-forward -n monitoring svc/otel-lgtm-grafana 3000:3000
```

Identifiants par défaut :
- Nom d'utilisateur : `admin`
- Mot de passe : Vérifier le déploiement ou définir via les valeurs

## 📖 Utilisation

### Accès aux Services
```bash
# Tableau de Bord Grafana
kubectl port-forward -n monitoring svc/otel-lgtm-grafana 3000:3000
# Naviguer vers http://localhost:3000

# Vérification de l'État du Composant IA
kubectl port-forward -n microservices svc/ai-component 8000:8000
curl http://localhost:8000/health
```

### Visualisation des Logs dans Grafana

1. Ouvrir Grafana sur `http://localhost:3000`
2. Naviguer vers **Explorer** → Sélectionner la source de données **Loki**
3. Filtrer les logs par :
   - Nom du service : `{service_name="votre-service"}`
   - Niveau de log : `{level="error"}`
   - ID de log : `{log_id="id-spécifique"}`

### Corrélation des Logs avec les Suggestions IA

Chaque log d'erreur possède un `log_id` unique. Utilisez-le pour trouver :
1. Le log d'erreur original du microservice
2. L'analyse générée par l'IA et les suggestions avec le `log_id` correspondant

### Surveillance du Composant IA
```bash
# Voir les logs du composant IA
kubectl logs -f -n microservices deployment/ai-component

# Vérifier les métriques de traitement
kubectl top pod -n microservices -l app=ai-component
```

## 📁 Structure du Projet
```
.
├── ai-component/                 # Microservice d'analyse IA
├── kafka-log-gateway/           # Service producteur Kafka
├── microservices-demo/          # Microservices de démonstration
├── OPTelemetry/                 # Configurations OpenTelemetry
│   ├── collector_ai.yaml        # Collecteur de logs IA
│   ├── collector_principal.yaml # Collecteur principal
│   └── instrumentation.yaml     # Config d'auto-instrumentation
│
├── OpTelemetryBackend/          # Déploiement de la stack LGTM
│   ├── otel-lgtm-deployment.yaml
│   ├── otel-lgtm-service.yaml
│   └── .otel-values.yaml.swp
│
├── docker-compose.yml           # Configuration de développement local
└── README.md
```

## 🔧 Composants

### Collecteur Principal (collector_principal.yaml)

Responsabilités :
- Reçoit tous les logs des microservices
- Ajoute un `log_id` unique à chaque entrée de log
- Filtre les logs de niveau erreur
- Exporte tous les logs vers Loki
- Envoie les logs d'erreur à kafka-logs-gateway

### kafka-logs-gateway

Un service FastAPI qui :
- Expose un endpoint HTTP pour recevoir les logs
- Agit comme producteur Kafka
- Publie les logs d'erreur sur `logs-topic`
- Gère les nouvelles tentatives et les accusés de réception

### Composant IA

Fonctionnalité principale :
- Consomme les logs depuis Kafka
- Extrait le `log_id` pour la traçabilité
- Analyse les erreurs à l'aide de LLMs
- Génère une analyse des causes racines
- Fournit des suggestions de remédiation
- Envoie les logs enrichis au collecteur IA

### Collecteur de Logs IA (collector_ai.yaml)

- Reçoit les suggestions générées par l'IA
- Maintient la corrélation du `log_id`
- Exporte vers Loki pour la visualisation

### Stack OTEL-LGTM

Stack d'observabilité intégrée fournissant :
- **Loki** : Stockage et interrogation des logs
- **Grafana** : Tableaux de bord unifiés
- **Tempo** : Traçage distribué
- **Prometheus** : Collecte de métriques

## 📊 Surveillance et Visualisation

### Tableaux de Bord Clés

1. **Vue d'Ensemble des Erreurs**
   - Nombre total d'erreurs
   - Erreurs par service
   - Tendances du taux d'erreur

2. **Analyse IA**
   - Temps de traitement par log
   - Taux de succès/échec
   - Modèles d'erreur les plus courants

3. **Santé du Système**
   - Métriques de retard Kafka
   - Performance du collecteur
   - Utilisation des ressources

### Création de Tableaux de Bord Personnalisés
```bash
# Importer un JSON de tableau de bord
kubectl cp custom-dashboard.json monitoring/otel-lgtm-grafana-pod:/tmp/
# Importer via l'interface Grafana : Dashboards → Import
```

## 🐛 Dépannage

### Problèmes Courants

**Les logs n'apparaissent pas dans Grafana**
```bash
# Vérifier le statut du collecteur
kubectl logs -n microservices deployment/otel-collector-principal

# Vérifier la connexion Loki
kubectl exec -n monitoring deployment/otel-lgtm -- wget -O- http://loki:3100/ready
```

**Erreurs de connexion Kafka**
```bash
# Vérifier que Kafka fonctionne
kubectl get pods -n kafka

# Vérifier les logs Kafka
kubectl logs -n kafka deployment/kafka

# Tester la connectivité
kubectl run -it --rm debug --image=busybox --restart=Never -- \
  nc -zv kafka-service.kafka.svc.cluster.local 9092
```

**Le composant IA ne traite pas les logs**
```bash
# Vérifier les logs du composant IA
kubectl logs -n microservices deployment/ai-component -f

# Vérifier le groupe de consommateurs Kafka
kubectl exec -n kafka deployment/kafka -- \
  kafka-consumer-groups.sh --bootstrap-server localhost:9092 --describe --group ai-consumer-group
```

**Utilisation élevée de la mémoire dans Minikube**
```bash
# Vérifier l'utilisation des ressources
kubectl top nodes
kubectl top pods --all-namespaces

# Augmenter les ressources Minikube
minikube stop
minikube delete
minikube start --cpus=6 --memory=12288
```

## 🤝 Contribution

Les contributions sont les bienvenues ! Veuillez suivre ces étapes :

1. Forker le dépôt
2. Créer une branche de fonctionnalité (`git checkout -b feature/fonctionnalite-incroyable`)
3. Commiter vos changements (`git commit -m 'Ajout d'une fonctionnalité incroyable'`)
4. Pousser vers la branche (`git push origin feature/fonctionnalite-incroyable`)
5. Ouvrir une Pull Request

## 📄 Licence

Ce projet est sous licence MIT - voir le fichier LICENSE pour plus de détails.

## 📚 Références

- [Documentation OpenTelemetry](https://opentelemetry.io/docs/)
- [Documentation Apache Kafka](https://kafka.apache.org/documentation/)
- [Documentation Grafana](https://grafana.com/docs/)
- [Documentation Kubernetes](https://kubernetes.io/docs/)
- [Documentation FastAPI](https://fastapi.tiangolo.com/)