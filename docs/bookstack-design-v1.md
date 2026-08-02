# BookStack Design — V1

## Objectif

Déployer BookStack comme première application officielle de la plateforme projet.

BookStack devient :
- la base documentaire centrale du projet
- le référentiel d’architecture
- le support du dossier AFPA

---

## 1. Rôle dans la plateforme

BookStack est le **service documentaire principal** :

- Centralisation de la documentation technique
- Structuration des livrables projet
- Support des équipes techniques
- Base de connaissances interne

---

## 2. Namespace Kubernetes

Namespace dédié :

bookstack

Objectifs :
- Isolation logique
- Gestion des ressources
- Séparation des responsabilités

---

## 3. Architecture applicative

### Composants déployés

1. Application BookStack
   - Conteneur web (PHP / Nginx)
   - Interface utilisateur

2. Base de données MariaDB
   - Instance dédiée au service
   - Hébergée dans le cluster (V1)

3. Stockage persistant applicatif
   - Fichiers BookStack
   - Uploads utilisateurs
   - Configuration

4. Stockage persistant base de données
   - Données MariaDB
   - Fichiers InnoDB

---

## 4. Exposition du service

### FQDN public
bookstack.behnam.fr

### Chaîne d’accès

Internet  
→ DNS OVH  
→ IP WAN OPNsense  
→ HAProxy (TLS termination)  
→ Traefik Ingress Controller  
→ Service Kubernetes  
→ Pod BookStack

---

## 5. Routage Kubernetes

### Ingress Controller
Traefik (déployé par défaut avec K3S)

### Ingress Resource
- Host-based routing
- Règles L7
- Redirection HTTP → HTTPS gérée au niveau Edge

---

## 6. Sécurité TLS

### Terminaison TLS
Effectuée sur HAProxy (Edge)

Avantages :
- Centralisation certificats
- Gestion simplifiée ACME
- Réduction complexité cluster

### Certificat
Wildcard : *.behnam.fr  
Géré par OPNsense ACME client

---

## 7. Stockage

### Persistent Volumes
Deux volumes persistants :

1. bookstack-data
   - Données applicatives
   - Fichiers utilisateurs

2. mariadb-data
   - Données base SQL

### StorageClass
local-path (par défaut K3S)

### Mode d’accès
ReadWriteOnce (RWO)

---

## 8. Choix d’architecture V1

### Simplicité volontaire
- Déploiement rapide
- Validation fonctionnelle prioritaire
- Faible complexité opérationnelle

### Base de données interne
MariaDB déployée dans le cluster :

Avantages :
- Simplicité
- Autonomie
- Déploiement rapide

Limites :
- Couplage applicatif
- Scalabilité limitée
- Sauvegarde à structurer

---

## 9. Intégration DevOps

BookStack est intégré à la plateforme :

- Déployé via manifests Kubernetes
- Versionnable via Git
- Compatible CI/CD futur
- Intégrable GitOps

---

## 10. Évolutions prévues (V2)

- Externalisation base de données
- Sauvegardes automatisées
- Haute disponibilité
- Authentification centralisée (SSO)
- Monitoring applicatif
- HTTPS de bout en bout (Edge → Ingress)
- Helm Chart officiel

---

## 11. Statut

V1 opérationnelle  
Service accessible publiquement  
Authentification configurée  
Documentation en cours d’intégration
