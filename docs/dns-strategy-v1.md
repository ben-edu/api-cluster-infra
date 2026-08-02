# DNS Strategy — V1 — AFPA Infrastructure Rebuild

## Objectif
Définir la stratégie de résolution de noms pour l’infrastructure projet :

- résolution publique Internet
- résolution interne LAN / VPN
- résolution interne Kubernetes
- intégration avec l’architecture Reverse Proxy (HAProxy → Traefik)

---

## 1. DNS Public (Internet)

**Fournisseur :** OVH  
**Domaine :** behnam.fr  

### Rôle
- Résolution publique des services exposés
- Point d’entrée des clients Internet
- Support de validation ACME (Let's Encrypt)

### Configuration
- Tous les sous-domaines publics pointent vers l’IP WAN d’OPNsense (Bare Metal #2)
- OPNsense constitue l’unique point d’entrée Internet
- La gestion des enregistrements DNS est assurée via OVH Manager

### Autorité DNS
OVH est l’autorité DNS publique du domaine.

### Exemple
app.behnam.fr → IP publique WAN OPNsense (BM#2)

---

## 2. Certificats TLS

**Gestionnaire :** OPNsense ACME Client  
**Méthode :** DNS-01 Challenge via API OVH  
**Autorité :** Let's Encrypt  

### Configuration
- Certificat wildcard : *.behnam.fr
- Déploiement automatique sur HAProxy
- Renouvellement automatique

---

## 3. Reverse Proxy Edge

**Composant :** HAProxy sur OPNsense  

### Rôle
- Point d’entrée HTTPS Internet
- Terminaison TLS centralisée
- Routage vers services internes
- Centralisation et contrôle des flux entrants

### Flux de routage
DNS public  
→ HAProxy (TLS termination)  
→ Traefik (Ingress Kubernetes)  
→ Services applicatifs

---

## 4. DNS Interne (Infrastructure LAN)

**Composant :** Unbound DNS sur OPNsense  

### Rôle
- Résolution des noms internes LAN
- Support des machines d’infrastructure
- Support VPN / Bastion / Administration
- Accès simplifié aux services internes

### Configuration
- Host Overrides pour machines internes
- Domain Overrides si nécessaire
- Intégration DHCP possible pour résolution automatique

### Autorité DNS interne
OPNsense (Unbound) est l’autorité DNS pour le LAN et le VPN.

---

## 5. DNS Kubernetes (Cluster interne)

**Composant :** CoreDNS natif du cluster K3S  

### Rôle
- Résolution interne des services Kubernetes
- Communication inter-pods et inter-services

### Format des noms
service.namespace.svc.cluster.local

### Remarque
Aucune configuration supplémentaire requise.

---

## 6. Architecture DNS Globale

### Accès Internet (externe)

Client Internet  
→ DNS OVH (autorité publique)  
→ IP WAN OPNsense (BM#2)  
→ HAProxy (Reverse proxy edge + TLS)  
→ Traefik (Ingress Controller Kubernetes)  
→ Services applicatifs

---

### Accès interne LAN / VPN

Client interne  
→ DNS OPNsense Unbound (autorité interne)  
→ Résolution noms internes  
→ Accès direct services LAN / Kubernetes

---

## 7. VM dns-01

Une VM DNS dédiée a été provisionnée mais n’est pas utilisée en V1.

Elle est conservée pour :

- une éventuelle V2
- besoins pédagogiques
- déploiement futur Bind9 / DNS dédié si requis
- mise en place d’une architecture DNS distribuée
