# Kubernetes Design — V1 (BM#2)

## Objectif

Définir l’architecture Kubernetes de la plateforme projet déployée sur Bare Metal #2.

Cette plateforme est dédiée au projet AFPA et isolée de l’infrastructure personnelle existante.

---

## 1. Choix de distribution

**Distribution :** K3S  

### Justification
- Kubernetes certifié CNCF
- Distribution légère adaptée aux environnements lab & edge
- Déploiement rapide et maintenance simplifiée
- Compatible outils DevOps standards (kubectl, Helm, CI/CD, GitOps)

---

## 2. Topologie du cluster

Cluster Kubernetes dédié au projet, hébergé sur BM#2.

### Architecture
- 1 nœud Control Plane
- 2 nœuds Workers

### Répartition des rôles
- Master : orchestration, API Server, scheduler
- Workers : exécution des workloads applicatifs

### Isolation
Le cluster projet est isolé :
- des services personnels BM#1
- des autres workloads de lab

---

## 3. Infrastructure virtuelle (Proxmox)

Le cluster est déployé sur machines virtuelles :

- k3s-master-01
- k3s-worker-01
- k3s-worker-02

### Hyperviseur
Proxmox VE sur Bare Metal #2

---

## 4. Réseau

### Segmentation
Nodes Kubernetes hébergés sur le LAN interne BM#2 :

172.20.100.0/24

### Exposition IP
- Aucune IP publique sur les nodes
- Les nodes ne sont pas exposés directement à Internet

### Communication inter-nodes
- Réseau L2 interne
- CNI : flannel (VXLAN overlay)

---

## 5. Exposition des services (V1)

### Modèle cible (aligné cahier des charges)

Internet  
→ OPNsense (WAN firewall)  
→ HAProxy (Reverse Proxy Edge + TLS)  
→ Traefik (Ingress Controller Kubernetes)  
→ Services Kubernetes

---

### Étapes de routage

1. DNS public résout vers IP WAN OPNsense
2. HAProxy :
   - termine TLS
   - route par hostname
3. Traefik :
   - Ingress Controller Kubernetes
   - routage L7 vers services applicatifs

---

### Accès HAProxy → Kubernetes

Connexion interne vers Traefik via :

**NodePort HTTP**

Sur chaque node :
- port NodePort exposé par le Service Traefik
- HAProxy load-balance vers les 3 nodes

---

## 6. DNS

### DNS Public
- Fournisseur : OVH
- Sous-domaines → IP WAN OPNsense

### DNS Interne
- Serveur : Unbound sur OPNsense
- Résolution des noms d’infrastructure LAN

### DNS Kubernetes
- CoreDNS natif du cluster
- Résolution interne des services

---

## 7. Sécurité réseau

### Principes
- Pas d’exposition directe des nodes
- Point d’entrée unique contrôlé
- Terminaison TLS centralisée
- Segmentation réseau via firewall

### Bénéfices
- Réduction surface d’attaque
- Architecture standard entreprise
- Alignement avec exigences pédagogiques

---

## 8. Évolutions prévues (V2)

- HTTPS HAProxy → Traefik
- Authentification centralisée (SSO)
- Network Policies Kubernetes
- Observabilité cluster avancée
- GitOps complet
