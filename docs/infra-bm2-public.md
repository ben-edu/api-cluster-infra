# Bare Metal #2 — Infrastructure (Public / Redacted)

## 1. Rôle dans l’architecture globale

Bare Metal #2 constitue la **plateforme projet dédiée**.

Il assure trois fonctions principales :

1. Edge Security Gateway  
   → Point d’entrée Internet sécurisé

2. Hyperviseur de la plateforme projet  
   → Hébergement du cluster Kubernetes et des VMs d’infrastructure

3. Site WireGuard (Site A)  
   → Interconnexion sécurisée avec Bare Metal #1 (Site B)

---

## 2. Plan d’exposition public (Two-Plane Design)

L’infrastructure utilise deux contextes publics distincts :

### 2.1 Plan Management (Hyperviseur)

- IP publique dédiée au host Proxmox
- Accès administration hyperviseur
- Non publié dans la documentation publique
- Accès restreint aux administrateurs

### 2.2 Plan Ingress Services (Edge Sécurité)

- IP publique dédiée au WAN du firewall OPNsense
- Point d’entrée unique des services exposés

Fonctions assurées :

- Reverse proxy (HAProxy)
- Terminaison TLS centralisée
- Gestion des certificats ACME
- Contrôle d’accès réseau
- Filtrage firewall

---

## 3. Segmentation Réseau Interne

L’infrastructure est segmentée en plusieurs zones logiques :

### LAN — Réseau interne principal
172.20.100.0/24

Usage :
- VMs d’infrastructure
- Nœuds Kubernetes
- Services internes
- Administration

---

### DMZ — Zone services exposables
10.20.30.0/24

Usage :
- Services intermédiaires
- Workloads exposés indirectement
- Zone tampon sécurité

---

### VLAN132 — Réseau isolé spécifique
172.17.132.0/24

Usage :
- Réseau segmenté complémentaire
- Isolation de charges spécifiques

---

### Transit WireGuard — Interconnexion sites
10.99.88.0/30

Usage :
- Tunnel site-to-site sécurisé
- Routage inter-datacenters

Rôle :
- BM#2 = Site A
- BM#1 = Site B
- Accès croisé aux réseaux internes

---

## 4. Reverse Proxy Edge

### Composant
HAProxy exécuté sur OPNsense

### Ports d’écoute
- HTTP : 80
- HTTPS : 443

### Fonctions assurées

- Point d’entrée HTTPS unique
- Terminaison TLS
- Routage par hostname (SNI)
- Protection des services internes
- Centralisation des flux applicatifs

---

## 5. Gestion des certificats TLS

### Composant
OPNsense ACME Client

### Méthode
DNS-01 challenge via API OVH

### Autorité
Let’s Encrypt

### Certificat utilisé
Wildcard : *.behnam.fr

### Avantages
- Gestion centralisée
- Renouvellement automatique
- Sécurisation homogène

---

## 6. Modèle d’exposition des services

Architecture cible :

Internet  
→ WAN OPNsense  
→ HAProxy (TLS termination)  
→ Services internes (LAN / Kubernetes)

Objectifs :

- Supprimer l’exposition directe des serveurs
- Centraliser la sécurité
- Standardiser l’architecture
- Aligner avec le cahier des charges

---

## 7. Politique d’accès administratif

### Objectif V1
Réduire l’exposition des services d’administration en L4.

### Mesures

- Réduction des NAT directs (SSH/RDP)
- Accès privilégié via VPN WireGuard
- Mise en place d’un Bastion d’administration
- Cible : Bastion sécurisé (ex : Teleport)

---

## 8. Hébergement des workloads projet

BM#2 héberge :

### Plateforme Kubernetes Projet
- Cluster dédié
- Nœuds sur LAN interne
- Aucune IP publique sur les nodes

### VMs d’infrastructure support
- DNS interne (optionnel V1)
- Bastion d’administration
- Services complémentaires projet

---

## 9. État des machines virtuelles

### En production
- OPNsense (Firewall / Edge Gateway)

### En service
- VMs projet (cluster Kubernetes)

### Héritage lab
- VMs de formation majoritairement arrêtées
- Réallocation progressive des ressources

---

## 10. Principes d’architecture appliqués

- Séparation des plans (Management / Ingress)
- Segmentation réseau stricte
- Point d’entrée unique sécurisé
- TLS centralisé
- Réduction surface d’attaque
- Infrastructure prête à industrialisation

---

## 11. Statut

Plateforme Edge opérationnelle  
Cluster projet hébergé  
Modèle d’exposition standardisé  
Durcissement progressif en cours
