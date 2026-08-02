# Terraform strategy

## Current Terraform phase
Terraform is currently used as a **non-destructive structure and mapping layer**.

The infrastructure already exists.
At this stage, Terraform is **not used to create production VMs**.

## Design choice
Because BM#1 and BM#2 are two independent Proxmox servers with separate API endpoints,
Terraform is split into two environments:

- environments/bm1
- environments/bm2

This is preferred over a single environment with provider aliases because:
- credentials are distinct
- lifecycle is distinct
- import will be easier to reason about
- hostname overlap does not create logical ambiguity in the Terraform layout

## Meaning of important fields
- platform_id: logical identifier of the physical platform (bm1 or bm2)
- target_node: real Proxmox node name used by the API (currently delfan on both servers)
- ip: real VM private IP, used as metadata, not as the current management path
- managed_by: marks that the VM already exists and is not to be created blindly

## Next Terraform phase
- create real API tokens on both BM#1 and BM#2
- run validate/plan independently for each environment
- design import strategy
- only then decide whether to import existing VMs into Terraform state
