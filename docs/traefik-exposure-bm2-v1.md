# Traefik Exposure — Bare Metal #2 — V1

## 1. Contexte

Le cluster Kubernetes du projet est déployé sur le LAN de Bare Metal #2.

La distribution K3S installe automatiquement :
- Traefik comme Ingress Controller
- Un Service de type LoadBalancer implémenté via ServiceLB (klipper-lb)

Ce composant permet l’exposition des services Kubernetes.

---

## 2. Architecture d’exposition

Modèle cible :

Internet  
→ OPNsense (WAN)  
→ HAProxy (reverse proxy edge + TLS termination)  
→ Traefik Ingress (cluster K3S)  
→ Services Kubernetes  

---

## 3. Implémentation K3S — Service Traefik

### Type de service

Type : LoadBalancer  
Implémentation : ServiceLB K3S (klipper-lb)

Spécificité K3S :
Le LoadBalancer n’utilise pas d’IP externe dédiée.
Il expose les ports via des NodePorts sur chaque nœud.

---

## 4. Nœuds exposés

Nodes K3S (LAN BM#2) :

- k3s-master-01 → 172.20.100.21  
- k3s-worker-01 → 172.20.100.22  
- k3s-worker-02 → 172.20.100.23  

---

## 5. Ports exposés (NodePort)

Traefik écoute sur :

HTTP : TCP 31681  
HTTPS : TCP 32508  

Ces ports sont ouverts sur **tous les nœuds**.

---

## 6. Intégration avec HAProxy (Edge)

HAProxy ne communique pas avec le ClusterIP,
mais directement avec les NodePorts exposés sur les nœuds.

### Backend HAProxy

Cibles configurées :

- 172.20.100.21:31681
- 172.20.100.22:31681
- 172.20.100.23:31681

Mode :
- HTTP interne
- TLS terminé au niveau HAProxy

---

## 7. Chaîne de routage complète

### Accès public

Client Internet  
→ DNS public (OVH)  
→ IP WAN OPNsense  
→ HAProxy (443/TLS)  
→ Forward HTTP vers Traefik NodePort  
→ Routage Ingress Kubernetes  
→ Service applicatif  
→ Pod

---

## 8. Sécurité & bonnes pratiques

- Aucun nœud Kubernetes exposé directement à Internet
- Aucun NodePort accessible publiquement
- Point d’entrée unique : HAProxy
- TLS centralisé au niveau firewall edge
- Routage basé sur hostname (SNI)

---

## 9. Remarques techniques

Bien que le service Traefik soit de type *LoadBalancer*,
le comportement réel correspond à :

LoadBalancer (K3S ServiceLB)  
→ exposition NodePort sur chaque nœud

Ce modèle est adapté aux environnements on-premise sans LoadBalancer matériel.

---

## 10. Statut

Traefik opérationnel  
Ingress fonctionnel  
Chaîne HAProxy → Traefik validée
