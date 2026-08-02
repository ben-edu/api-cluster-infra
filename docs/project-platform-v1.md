# Plateforme Projet AFPA — Cadrage Officiel V1

## 1. Contexte

Ce document formalise la plateforme technique mise en œuvre dans le cadre du stage AFPA.

Le cahier des charges formateur définit :
- une refonte d’infrastructure
- une approche professionnelle (séparation des environnements)
- une architecture type :  
  Internet → Firewall → Reverse Proxy → Ingress → Services
- une logique DevOps industrialisable

---

## 2. Contraintes imposées par le cahier des charges

Le projet doit :

- respecter une architecture réseau segmentée
- utiliser un reverse proxy en frontal
- exposer les services via un ingress Kubernetes
- mettre en œuvre une plateforme industrialisable
- permettre l’automatisation (Ansible / Terraform / CI/CD)
- produire une documentation d’exploitation claire

---

## 3. Stratégie d’adaptation autorisée (Option B)

Le formateur autorise l’usage d’outils équivalents si la logique technique est respectée.

Choix effectués :

| Exigence cible | Implémentation retenue |
|----------------|------------------------|
| GitLab CI/CD | Jenkins + GitHub |
| Artifactory | Harbor |
| Monitoring VM | Monitoring déployé sur Kubernetes |
| ESXi cluster | Proxmox cluster |
| K8S standard | K3S (distribution certifiée CNCF) |

Objectif : respecter l’esprit de l’architecture tout en utilisant l’infrastructure existante.

---

## 4. Architecture retenue — Vue d’ensemble

### Principe fondamental
Le cluster K3S existant (BM#1) n’est pas modifié.

Une nouvelle plateforme Kubernetes dédiée au projet est déployée sur Bare Metal #2.

---

## 5. Répartition des rôles par infrastructure

### Bare Metal #2 — Plateforme Projet

Héberge l’environnement officiel du projet :

- Cluster Kubernetes dédié
  - 1 control plane
  - 2 workers
- DNS interne du projet
- Services applicatifs du projet
- Reverse proxy frontal
- Firewall d’entrée

Rôle :
> Environnement de production pédagogique

---

### Bare Metal #1 — Infrastructure existante

Continue d’héberger des services personnels et existants :

- Jenkins CI
- Harbor Registry
- Services IA
- Services d’hébergement
- Outils DevOps personnels

Rôle :
> Infrastructure support / hors périmètre principal du projet

---

## 6. Modèle d’exposition des services (architecture cible)

Internet  
→ Firewall (BM#2)  
→ Reverse Proxy Edge (HAProxy)  
→ Ingress Controller Kubernetes (Traefik)  
→ Services applicatifs  

---

## 7. Objectifs techniques de la plateforme

- Isoler la plateforme projet des services personnels
- Permettre une démonstration claire de l’architecture
- Reproduire un modèle professionnel réel
- Préparer l’industrialisation (GitOps / CI/CD / IaC)
- Centraliser la documentation technique

---

## 8. État d’avancement actuel

Plateforme Kubernetes :
- Cluster K3S opérationnel
- Réseau LAN validé
- DNS public opérationnel
- Reverse proxy fonctionnel
- Ingress opérationnel
- Stockage persistant validé

Applications :
- BookStack déployé (documentation interne)

---

## 9. Prochaine phase du projet

1. Stabilisation de la plateforme technique
2. Remise en ordre complète de la documentation
3. Déploiement d’OpenProject comme outil de pilotage
4. Poursuite des travaux applicatifs demandés par le formateur
