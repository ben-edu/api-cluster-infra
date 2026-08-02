# Refonte infrastructure — Stage AFPAo

## Objectif
Reproduire l’architecture et les exigences du cahier des charges (catalogue de services, sécurité, automatisation, sauvegardes, supervision),
en exécutant l’implémentation sur une infrastructure OVH personnelle.

## Conformité / Équivalences (option B)
- GitLab (CDC) -> GitHub + Jenkins (implémentation équivalente)
- Artifactory (CDC) -> Harbor (implémentation équivalente)
- Cluster ESXi (CDC) -> Proxmox (implémentation équivalente)

## Livrables
- Catalogue de services (AS-IS puis TO-BE)
- Schémas réseau / architecture
- Procédures d’exploitation
- Sauvegarde / restauration + tests de restauration
- Automatisation (Ansible / Terraform selon périmètre)

## Arborescence
- docs/ : documentation (catalogue, procédures, notes)
- diagrams/ : schémas exportés (png/pdf)
- infrastructure/ : infra (proxmox/terraform, inventaires, réseaux)
- ansible/ : playbooks + templates
- kubernetes/ : manifests/helm/argocd
- applications/ : applications “réelles” du projet (pas de simple app test)
- test
