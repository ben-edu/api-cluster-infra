# Ingress Validation — Bare Metal #2 — V1

## 1. Objectif

Valider la chaîne complète d’exposition d’un service Kubernetes via l’architecture cible V1.

Cette validation confirme que l’architecture réseau, le reverse proxy et l’ingress Kubernetes
fonctionnent de bout en bout pour l’exposition des services applicatifs.

---

## 2. Chaîne d’exposition validée

Client Internet  
→ DNS Public OVH  
→ WAN Firewall (OPNsense)  
→ Reverse Proxy HAProxy (terminaison TLS)  
→ Traefik Ingress (K3S) via NodePort  
→ Service Kubernetes  
→ Pod applicatif  

---

## 3. Services validés

### A. Validation technique initiale
Application : Nginx (workload de test)

- Namespace : validation
- Service : ClusterIP
- Ingress : host-based routing via Traefik

Résultat :
La page par défaut Nginx est accessible publiquement.

---

### B. Validation applicative réelle
Application : BookStack

- Namespace : bookstack
- Service : ClusterIP
- Ingress : bookstack.behnam.fr
- Base de données : MariaDB dédiée
- Stockage : PersistentVolumeClaims

Résultat :
Interface BookStack accessible publiquement en HTTPS.
Authentification fonctionnelle.
Service opérationnel.

---

## 4. Backend HAProxy

Traefik exposé via NodePort HTTP :

- 172.20.100.21:31681
- 172.20.100.22:31681
- 172.20.100.23:31681

Terminaison TLS réalisée sur HAProxy (OPNsense).

---

## 5. FQDN publics utilisés

- k3s-master.behnam.fr (validation technique)
- bookstack.behnam.fr (validation applicative)

---

## 6. Conclusion

La chaîne d’exposition complète est validée :

DNS → Firewall → Reverse Proxy → Ingress → Kubernetes → Application

L’architecture cible V1 est fonctionnelle et prête pour le déploiement
des futurs services du projet.
