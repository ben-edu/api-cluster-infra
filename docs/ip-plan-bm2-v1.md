# IP Plan — Bare Metal #2 —	 V1

## 1. Objectif

Ce document définit le plan d’adressage IP de la plateforme projet hébergée sur Bare Metal #2.

Il couvre :
- la segmentation réseau
- les conventions de nommage
- les réservations DHCP
- les principes d’exposition

---

## 2. Segments Réseau

### LAN — Réseau principal Infrastructure & Kubernetes
Subnet : 172.20.100.0/24  
Gateway : 172.20.100.1 (OPNsense LAN)

Usage :
- Nœuds Kubernetes
- Services d’infrastructure
- Administration
- Workloads internes projet

---

### DMZ — Zone services intermédiaires
Subnet : 10.20.30.0/24

Usage :
- Services exposables indirectement
- Segmentation sécurité

---

### VLAN132 — Réseau isolé complémentaire
Subnet : 172.17.132.0/24

Usage :
- Réseau segmenté pour workloads spécifiques

---

### Transit WireGuard — Interconnexion datacenters
Subnet : 10.99.88.0/30

Usage :
- Tunnel site-to-site sécurisé
- Routage entre BM#2 (Site A) et BM#1 (Site B)

---

## 3. Conventions de nommage des machines

Format :
role-index

Exemples :
- k3s-master-01
- k3s-worker-01
- k3s-worker-02
- dns-01
- bastion-01 (réservé V2)

---

## 4. Réservations DHCP — LAN BM#2

Les adresses sont réservées dans OPNsense DHCP pour garantir la stabilité.

### Infrastructure support
dns-01 → 172.20.100.10

---

### Cluster Kubernetes Projet

k3s-master-01 → 172.20.100.21  
Rôle : Control Plane

k3s-worker-01 → 172.20.100.22  
Rôle : Worker Node

k3s-worker-02 → 172.20.100.23  
Rôle : Worker Node

---

## 5. Principes d’exposition réseau

### Aucune IP publique sur :
- nœuds Kubernetes
- VMs d’infrastructure
- services internes

---

### Point d’entrée unique Internet
Tous les services publics passent par :

Internet  
→ WAN OPNsense  
→ HAProxy (Reverse Proxy + TLS)  
→ Services internes

---

### DNS public
Les FQDN publics pointent vers :
IP WAN OPNsense (Bare Metal #2)

Exemple :
app.behnam.fr → IP WAN Firewall

---

### Accès administratif
Objectif :
- Réduire exposition L4 directe
- Centraliser accès via VPN WireGuard
- Bastion d’administration (V2)

---

## 6. Réservations futures (V2)

bastion-01 → IP réservée à définir  
monitoring-01 → si externalisation stack monitoring  
registry-mirror-01 → optimisation CI/CD

---

## 7. Principes d’architecture appliqués

- Plan d’adressage clair
- DHCP réservé = stabilité
- Séparation réseau stricte
- No Public IP on workloads
- Alignement sécurité & bonnes pratiques
- Préparation industrialisation

---

## 8. Statut

Plan d’adressage validé  
Réservations DHCP configurées  
Conforme architecture cible
