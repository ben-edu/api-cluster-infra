# Infrastructure OVH — Vue d’ensemble — AS-IS

## Objectif

Ce document présente la vue globale de l’infrastructure OVH utilisée dans le cadre du projet.

Il distingue :
- l’infrastructure existante personnelle
- la plateforme dédiée au projet AFPA

---

# 1. Bare Metal #1 — Infrastructure existante

## Rôle
Plateforme de services personnels et DevOps existants.

## Hyperviseur
Proxmox VE

## Exposition réseau
Certaines VMs disposent d’une IP publique directe.

## Cluster Kubernetes existant

Node name : k3s-master-01  
VM ID : 114  

### Réseau
Exposition directe Internet (L3/L4) via vmbr0

### Stack technique
- Container runtime : containerd
- CNI : flannel
- Distribution : K3S

### Namespaces présents
- auth
- cert-manager
- cloud
- monitoring
- jenkins
- preprod

### État
Cluster en production pour usages personnels.

### Limite d’architecture
Ce cluster est directement exposé à Internet.

Il ne respecte pas le modèle cible :
Internet → Firewall → Reverse Proxy → Ingress → Services

Ce point est identifié comme non conforme à l’architecture cible.

---

# 2. Bare Metal #2 — Plateforme Projet AFPA

## Rôle
Plateforme dédiée au projet de refonte d’infrastructure.

Objectifs :
- environnement isolé
- conformité avec le cahier des charges
- architecture industrialisable

## Hyperviseur
Proxmox VE

## Architecture réseau
- Firewall edge : OPNsense
- Reverse proxy : HAProxy
- Segmentation réseau LAN / DMZ / VLAN
- Site-to-site VPN WireGuard avec BM#1

## Cluster Kubernetes Projet

Distribution : K3S  
Topologie :
- 1 master
- 2 workers

Réseau :
- Nodes sur LAN privé
- Aucune IP publique sur les nodes

## Modèle d’exposition

Internet  
→ OPNsense (Firewall)  
→ HAProxy (Reverse Proxy + TLS)  
→ Traefik (Ingress Kubernetes)  
→ Services applicatifs  

Ce modèle est conforme au cahier des charges.

---

# 3. Positionnement architectural

## BM#1
Infrastructure existante conservée.
Non modifiée dans le cadre du projet.

## BM#2
Nouvelle plateforme projet.
Support principal des travaux AFPA.

---

# 4. Statut

BM#1 : Production (hors périmètre projet)  
BM#2 : Plateforme projet active
