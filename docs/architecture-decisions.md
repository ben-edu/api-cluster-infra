# Architecture Decision Records (ADR)
## Projet Refonte Infrastructure — AFPA

Ce document trace les décisions d’architecture prises durant le projet.
Chaque décision est justifiée techniquement et pédagogiquement.

---

## ADR-001 — Plateforme projet dédiée sur Bare Metal #2

### Contexte
Une infrastructure personnelle existante est déjà en production sur Bare Metal #1.

Le projet AFPA nécessite :
- un environnement isolé
- une architecture claire
- une démonstration pédagogique sans interférence

### Décision
Déployer une plateforme Kubernetes dédiée au projet sur Bare Metal #2.

### Justification
- Isolation claire des environnements
- Réduction des risques sur les services existants
- Meilleure lisibilité pédagogique
- Respect des bonnes pratiques d’architecture

### Alternatives
- Réutiliser le cluster existant (BM#1)  
  → rejeté : trop de dépendances personnelles

### Statut
✅ Validé et implémenté

---

## ADR-002 — Choix de K3S comme distribution Kubernetes

### Contexte
Le cahier des charges impose Kubernetes sans préciser la distribution.

### Décision
Utiliser K3S (distribution CNCF certifiée) au lieu d’un Kubernetes vanilla.

### Justification
- Plus léger pour environnement lab
- Déploiement simplifié
- Compatible Kubernetes standard
- Adapté aux ressources disponibles

### Alternatives
- Kubernetes kubeadm  
  → plus lourd à maintenir
- MicroK8s  
  → moins utilisé en production

### Statut
✅ Validé et implémenté

---

## ADR-003 — Modèle d’exposition des services

### Contexte
Le cahier des charges cible :
Internet → Firewall → Reverse Proxy → Ingress → Services

L’architecture initiale exposait un nœud K3S directement sur Internet.

### Décision
Standardiser l’exposition via un point d’entrée unique :

Internet  
→ OPNsense (Firewall WAN)  
→ HAProxy (Reverse Proxy Edge + TLS)  
→ Traefik (Ingress Controller Kubernetes)  
→ Services applicatifs  

### Justification
- Alignement avec architecture cible professionnelle
- Centralisation du TLS
- Contrôle d’accès réseau
- Simplification de l’exploitation

### Alternatives
- Exposition directe NodePort  
  → rejetée : non conforme aux bonnes pratiques

### Statut
✅ Validé et implémenté

---

## ADR-004 — Mutualisation du backend HAProxy vers Traefik

### Contexte
Plusieurs services Kubernetes sont exposés via Traefik.
Chaque service possède un hostname distinct.

### Décision
Utiliser un backend HAProxy mutualisé vers les NodePorts Traefik.

### Justification
- Architecture scalable
- Simplification de configuration
- Routage par hostname via Ingress
- Bonne séparation Edge / Cluster

### Alternatives
- Un backend par service  
  → complexité inutile

### Statut
✅ Validé et implémenté

---

## ADR-005 — Stratégie DNS

### Contexte
Besoin de :
- DNS public pour exposition Internet
- DNS interne pour résolution LAN

### Décision
- DNS public : OVH
- Certificats : ACME DNS-01 via API OVH
- DNS interne : OPNsense Unbound

### Justification
- Simplicité d’exploitation
- Pas de VM DNS supplémentaire
- Intégration firewall + résolution interne

### Alternatives
- VM DNS dédiée  
  → rejetée pour la V1 (complexité inutile)

### Statut
✅ Validé et implémenté

---

## ADR-006 — Outils DevOps équivalents (Option B)

### Contexte
Le cahier des charges propose certains outils spécifiques.

### Décision
Utiliser des équivalents compatibles :

| Outil cible | Implémentation |
|------------|----------------|
| GitLab CI/CD | Jenkins + GitHub |
| Artifactory | Harbor |
| ESXi | Proxmox |
| Monitoring VM | Monitoring Kubernetes |

### Justification
- Réutilisation de l’infrastructure existante
- Respect des objectifs pédagogiques
- Réalisme professionnel

### Statut
✅ Validé et implémenté

---

## ADR-007 — Documentation centralisée

### Décision
Utiliser :
- GitHub → documentation technique versionnée
- BookStack → documentation d’exploitation interne

### Justification
- Séparation documentation technique / utilisateur
- Bonne pratique professionnelle
- Base pour audit et maintenance

### Statut
✅ Validé et implémenté
