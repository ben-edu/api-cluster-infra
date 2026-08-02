# Documentation Index — AFPA Infrastructure Rebuild

## Objectif
Centraliser, organiser et fiabiliser la documentation du projet avant la poursuite des travaux techniques.

## Règles
- Cette documentation reflète l’état réel du projet
- BM#2 est la plateforme principale du projet
- BM#1 reste une infrastructure existante de référence, mais hors périmètre principal de la V1 projet
- BookStack est la base documentaire interne du projet
- GitHub contient la version technique et versionnée des documents

---

## 1. Documents de référence actifs

### Cadrage projet
- `project-platform-v1.md`
- `architecture-decisions.md`
- `catalogue-services.md`

### Infrastructure BM#2
- `infra-bm2-public.md`
- `ip-plan-bm2-v1.md`
- `vm-specs-bm2-v1.md`

### Kubernetes / exposition
- `k8s-design-v1.md`
- `k3s-network-requirements-bm2-v1.md`
- `traefik-exposure-bm2-v1.md`
- `ingress-validation-bm2.md`

### DNS / reverse proxy
- `dns-strategy-v1.md`

### Applications
- `bookstack-design-v1.md`

---

## 2. Documents à revoir / reclasser

- `infra-ovh.md`  
  Statut proposé : document d’archive / référence historique BM#1

---

## 3. Ordre de révision documentaire

1. `project-platform-v1.md`
2. `architecture-decisions.md`
3. `catalogue-services.md`
4. `dns-strategy-v1.md`
5. `infra-bm2-public.md`
6. `ip-plan-bm2-v1.md`
7. `vm-specs-bm2-v1.md`
8. `k8s-design-v1.md`
9. `k3s-network-requirements-bm2-v1.md`
10. `traefik-exposure-bm2-v1.md`
11. `ingress-validation-bm2.md`
12. `bookstack-design-v1.md`

---

## 4. Synchronisation avec BookStack

Les documents techniques versionnés dans GitHub doivent ensuite être adaptés et saisis dans BookStack sous une forme plus lisible :

- Vue d’ensemble projet
- Architecture cible
- Réseau et exposition
- DNS / reverse proxy
- Kubernetes
- Applications déployées
- Décisions d’architecture
- Procédures d’exploitation

---

## 5. Prochaine phase après documentation

Après stabilisation de cette documentation :
- déploiement de OpenProject
- utilisation de OpenProject comme base de pilotage du projet
