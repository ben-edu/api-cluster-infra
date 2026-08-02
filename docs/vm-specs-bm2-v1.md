# VM Specifications — Bare Metal #2 — V1

## 1. Contexte

Hyperviseur : Proxmox VE  
Plateforme : Bare Metal #2 (plateforme projet AFPA)  

Réseau LAN : 172.20.100.0/24  
Passerelle : 172.20.100.1 (OPNsense LAN)

---

# 2. VM Infrastructure

## dns-01

Rôle : VM DNS interne (non utilisée en V1)

Hostname : dns-01  
FQDN interne : dns-01.lan  

CPU : 1 vCPU  
RAM : 1 GB  
Disque : 30 GB  

IP : 172.20.100.10  

Objectif :
- Prévue pour service DNS dédié (Bind9 / split-DNS)
- Conservée pour besoins pédagogiques ou V2

Statut V1 :
DNS interne assuré par OPNsense (Unbound)

---

# 3. Cluster Kubernetes — K3S

## k3s-master-01

Rôle : Control Plane Kubernetes

Hostname : k3s-master-01  
FQDN interne : k3s-master-01.lan  

CPU : 2 vCPU  
RAM : 4 GB  
Disque : 70 GB  

IP : 172.20.100.21  

Fonctions :
- API Server Kubernetes
- Scheduler
- Controller Manager
- etcd embarqué (K3S)

---

## k3s-worker-01

Rôle : Worker Node Kubernetes

Hostname : k3s-worker-01  
FQDN interne : k3s-worker-01.lan  

CPU : 2 vCPU  
RAM : 4 GB  
Disque : 40 GB  

IP : 172.20.100.22  

---

## k3s-worker-02

Rôle : Worker Node Kubernetes

Hostname : k3s-worker-02  
FQDN interne : k3s-worker-02.lan  

CPU : 2 vCPU  
RAM : 4 GB  
Disque : 40 GB  

IP : 172.20.100.23  

---

# 4. Modèle Réseau — Exposition

### Flux Internet

Internet  
→ OPNsense WAN  
→ HAProxy (Reverse Proxy Edge + TLS termination)  
→ NodePort Traefik  
→ Ingress Kubernetes  
→ Services applicatifs  

---

# 5. Principes d’architecture

- Aucun nœud Kubernetes n’a d’IP publique
- Exposition centralisée via firewall edge
- TLS terminé au niveau HAProxy
- Cluster isolé sur LAN privé
- Séparation infra existante / plateforme projet

---

# 6. Statut

Cluster Kubernetes opérationnel  
Infrastructure prête pour déploiement applicatif
