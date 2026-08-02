# K3S Network Requirements — Bare Metal #2 — V1

## 1. Objectif

Définir les exigences réseau nécessaires au fonctionnement du cluster Kubernetes (K3S) dédié au projet, déployé sur le LAN de Bare Metal #2.

Ce document sert de référence pour :
- configuration firewall
- validation sécurité réseau
- documentation d’architecture

---

## 2. Contexte d’architecture

Cluster Kubernetes :
- Distribution : K3S
- Localisation : LAN BM#2
- Exposition Internet : via OPNsense + HAProxy (reverse proxy edge)

Modèle d’accès :
Internet  
→ OPNsense (WAN)  
→ HAProxy (TLS termination)  
→ Traefik Ingress (NodePort)  
→ Services Kubernetes  

---

## 3. Nœuds concernés

### Infrastructure LAN — 172.20.100.0/24

dns-01 → 172.20.100.10  
k3s-master-01 → 172.20.100.21  
k3s-worker-01 → 172.20.100.22  
k3s-worker-02 → 172.20.100.23  

Gateway LAN :  
172.20.100.1 (OPNsense)

---

## 4. Flux indispensables — Fonctionnement cluster

### 4.1 Control Plane — API Kubernetes

Workers → Master

TCP 6443  
Rôle : API Kubernetes (orchestration cluster)

---

### 4.2 Réseau des Pods — Overlay (Flannel VXLAN)

Tous les nœuds ↔ tous les nœuds

UDP 8472  
Rôle : encapsulation VXLAN pour communication inter-pods

---

### 4.3 Résolution DNS interne (optionnel V1)

Clients LAN → dns-01

UDP 53  
TCP 53  
Rôle : résolution des noms internes infrastructure

Remarque :  
Le cluster K3S utilise CoreDNS en interne pour :
*.svc.cluster.local

---

## 5. Flux Ingress — Entrée des services applicatifs

### Reverse Proxy Edge → Cluster Kubernetes

HAProxy (OPNsense) → Traefik Ingress (NodePort)

Mode d’exposition : NodePort Kubernetes

- TLS terminé sur HAProxy (443)
- Trafic HTTP forward vers nodes K3S

Ports NodePort utilisés (V1) :
- HTTP : TCP 31681
- HTTPS : TCP 32508 (réservé V2 si passthrough TLS)

Destination :
- k3s-master-01 : NodePort
- k3s-worker-01 : NodePort
- k3s-worker-02 : NodePort

---

## 6. Politique Firewall recommandée (V1)

### LAN BM#2 — règles minimales nécessaires

Autoriser :

- Trafic complet entre nœuds K3S
  → nécessaire pour stabilité cluster

- TCP 6443 vers k3s-master-01
  → API Kubernetes

- UDP 8472 entre tous les nœuds
  → réseau overlay pods

- TCP NodePort depuis firewall vers nœuds K3S
  → exposition des applications

---

### Approche sécurité V1

Priorité :
Stabilité du cluster > micro-segmentation

Donc :
- Règles inter-LAN permissives en V1
- Durcissement progressif en V2

---

## 7. Contraintes d’architecture

- Aucun nœud Kubernetes exposé directement sur Internet
- Aucun service NodePort accessible publiquement
- Point d’entrée unique : HAProxy (Firewall Edge)
- TLS centralisé
- Routage par hostname (SNI)

---

## 8. DNS & Résolution

### DNS Public
OVH DNS :
Sous-domaines → IP WAN OPNsense

---

### DNS Interne
Unbound DNS (OPNsense)

Rôle :
- Résolution LAN
- Support admin
- Support VPN/Bastion

---

### DNS Kubernetes
CoreDNS intégré au cluster

Résolution interne :
service.namespace.svc.cluster.local

---

## 9. Bonnes pratiques appliquées

- Architecture Zero Public Node
- Reverse proxy centralisé
- Séparation Edge / Cluster
- Overlay réseau standard Kubernetes
- Alignement cahier des charges
- Préparation industrialisation

---

## 10. Statut

Configuration réseau validée  
Cluster fonctionnel  
Ingress opérationnel via HAProxy
