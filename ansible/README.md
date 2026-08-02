# Ansible - AFPA Infra Automation

Ce répertoire contient le socle Ansible du projet.

## Objectif
Mettre en place une base propre pour :
- inventory
- group_vars / host_vars
- playbooks
- rôles
- standardisation progressive des nœuds Linux

## Périmètre initial
Phase 8.1 :
- socle Ansible
- inventory
- conventions
- bootstrap baseline Linux

## Convention
- inventories/lab : inventaire actif de la maquette
- playbooks : playbooks d'exécution
- roles : rôles Ansible
- files : fichiers statiques
- templates : modèles Jinja2
- vaults/ : fichiers Vault (secrets chiffrés, hors group_vars)
- docs : notes d'exploitation Ansible

## Gestion des secrets avec Ansible Vault

Les variables sensibles (tokens API, mots de passe) sont stockées dans des
fichiers `vault.yml` chiffrés avec **ansible-vault**.

### Structure

```
vaults/
  lab/
    vault.example.yml   ←  versionné, valeurs factices (documentation uniquement)
    vault.yml           ←  NON versionné, chiffré avec ansible-vault
```

- `vault.example.yml` contient des valeurs placeholders (ex. `CHANGE_ME_*`).
  Il est versionné et sert de documentation des variables attendues.
- `vault.yml` contient les vraies valeurs, est chiffré avec `ansible-vault`,
  et est exclu de Git via `.gitignore`.
- Les tokens Proxmox sont organisés en dictionnaire structuré
  (`vault_proxmox_api_tokens.bm1.*` / `bm2.*`) pour supporter
  les deux plateformes bare-metal.
- **Les fichiers Vault sont intentionnellement placés en dehors de
  `group_vars/` ou `host_vars/`** : Ansible ne charge pas automatiquement
  les fichiers situés sous `vaults/`. Seuls les playbooks qui déclarent
  explicitement `vars_files:` avec le chemin du vault.yml devront fournir
  le mot de passe Vault.

### Variables vault attendues

| Variable vault | Consommée par | Usage |
|---|---|---|
| `vault_proxmox_api_tokens.bm1.token_id` | *(ad-hoc / Terraform)* | Identifiant de token API Proxmox — BM1 |
| `vault_proxmox_api_tokens.bm1.token_secret` | *(ad-hoc / Terraform)* | Secret de token API Proxmox — BM1 |
| `vault_proxmox_api_tokens.bm2.token_id` | *(ad-hoc / Terraform)* | Identifiant de token API Proxmox — BM2 |
| `vault_proxmox_api_tokens.bm2.token_secret` | *(ad-hoc / Terraform)* | Secret de token API Proxmox — BM2 |
| `vault_jenkins_admin_token` | `jenkins_service` → `jenkins_admin_token` | Token admin Jenkins (API) |
| `vault_harbor_admin_password` | `harbor_service` → `harbor_admin_password` | Mot de passe admin Harbor (registry) |

Les variables opérationnelles dans les defaults des rôles sont définies ainsi :

```yaml
# roles/jenkins_service/defaults/main.yml
jenkins_admin_token: "{{ vault_jenkins_admin_token | default('') }}"

# roles/harbor_service/defaults/main.yml
harbor_admin_password: "{{ vault_harbor_admin_password | default('') }}"
```

### Structure du dictionnaire Proxmox

Les tokens Proxmox sont organisés en dictionnaire pour supporter
les deux plateformes bare-metal (BM1 et BM2) :

```yaml
vault_proxmox_api_tokens:
  bm1:
    token_id: "…"
    token_secret: "…"
  bm2:
    token_id: "…"
    token_secret: "…"
```

Référence dans un playbook ou template :

```yaml
"{{ vault_proxmox_api_tokens.bm1.token_id }}"
"{{ vault_proxmox_api_tokens.bm2.token_secret }}"
```

Ce mécanisme permet :
- une exécution sans fichier `vault.yml` (les valeurs par défaut sont vides) ;
- une séparation claire entre l'interface (variable de rôle) et le stockage
  (fichier vault) ;
- une validation syntaxique des playbooks même en l'absence du vault ;
- une isolation du vault : seuls les playbooks avec `vars_files:` explicite
  nécessitent `--ask-vault-pass`.

### Créer le fichier vault.yml initial

```bash
cd vaults/lab/

# 1. Copier le fichier d'exemple (contient des placeholders uniquement)
cp vault.example.yml vault.yml

# 2. Éditer avec les vraies valeurs
$EDITOR vault.yml

# 3. Chiffrer avec ansible-vault
ansible-vault encrypt vault.yml
```

### Modifier un fichier vault.yml existant

```bash
ansible-vault edit vaults/lab/vault.yml
```

### Fournir le mot de passe Vault à l'exécution

```bash
# Option A — fichier (pratique pour CI/CD)
ansible-playbook playbooks/baseline.yml --vault-password-file .vault-password

# Option B — invite interactive (recommandé pour usage manuel)
ansible-playbook playbooks/baseline.yml --ask-vault-pass
```

### Fichiers ignorés par Git

Cf. `.gitignore` à la racine du projet :

```gitignore
ansible/inventories/**/group_vars/**/vault.yml
ansible/inventories/**/host_vars/**/vault.yml
ansible/vaults/**/vault.yml
*.vault-password
.vault-password
```
