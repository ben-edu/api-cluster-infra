# Catalogue de Services — Plateforme Projet AFPA

## 1. Objectif

Ce document recense les services techniques déployés sur la plateforme projet.

Il constitue une vue d’exploitation :
- inventaire des services
- rôles fonctionnels
- statut opérationnel
- dépendances techniques

---

## 2. Infrastructure d’hébergement

### Hyperviseur
Service : Proxmox VE  
Rôle : Virtualisation de l’ensemble des machines virtuelles  
Statut : Production  

---

### Firewall & Gateway
Service : OPNsense  
Rôle :
- Sécurité réseau
- Routage LAN/WAN
- Point d’entrée Internet
- NAT et filtrage

Statut : Production  

---

### Reverse Proxy Edge
Service : HAProxy  
Rôle :
- Point d’entrée unique HTTPS
- Terminaison TLS
- Routage vers services internes

Statut : Production  

Dépendances :
- Certificats ACME
- DNS public

---

## 3. Plateforme Kubernetes

### Orchestrateur de conteneurs
Service : Kubernetes (K3S)  
Rôle :
- Exécution des workloads conteneurisés
- Déploiement des services applicatifs
- Gestion réseau et stockage

Statut : Production  

Composants :
- Control plane
- Workers
- Ingress controller (Traefik)

---

### Ingress Controller
Service : Traefik  
Rôle :
- Reverse proxy interne Kubernetes
- Routage HTTP par hostname
- Intégration avec HAProxy edge

Statut : Production  

---

## 4. Plateforme DevOps

### Intégration Continue / Déploiement Continu
Service : Jenkins  
Rôle :
- Pipelines CI/CD
- Build des images conteneurs
- Déploiements automatisés

Statut : Production (hors périmètre principal projet)

Dépendances :
- Registry
- Kubernetes API

---

### Registre d’images conteneur
Service : Harbor  
Rôle :
- Stockage d’images Docker
- Gestion des projets
- Scan de vulnérabilités

Statut : Production (hors périmètre principal projet)

Utilisé par :
- Jenkins
- Kubernetes

---

## 5. Services applicatifs déployés

### Documentation interne
Service : BookStack  
Rôle :
- Base documentaire d’exploitation
- Centralisation des procédures et décisions

Statut : Production  

Dépendances :
- Kubernetes
- Base de données MariaDB

---

## 6. Monitoring (prévu)

Stack cible :
- Prometheus
- Grafana
- Alertmanager

Rôle :
- Supervision plateforme
- Collecte métriques
- Alerting

Statut : Prévu (non déployé)

---

## 7. Sécurité

Principes appliqués :

- Terminaison TLS centralisée
- Segmentation réseau LAN / WAN
- Firewalling strict
- Certificats ACME automatisés
- Authentification centralisée
- Journalisation

---

## 8. Synthèse d’exploitation

| Domaine | Service | Statut |
|--------|---------|--------|
| Virtualisation | Proxmox | Production |
| Sécurité réseau | OPNsense | Production |
| Reverse proxy edge | HAProxy | Production |
| Orchestration conteneurs | K3S | Production |
| Ingress Kubernetes | Traefik | Production |
| CI/CD | Jenkins | Production (support) |
| Registry conteneurs | Harbor | Production (support) |
| Documentation interne | BookStack | Production |
| Monitoring | Prometheus/Grafana | Prévu |
