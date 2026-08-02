# Terraform import strategy

## Current objective
The current goal is not to create new VMs.
The goal is to import already existing Proxmox VMs into Terraform state in a conservative way.

## Safety principles
- use one Terraform environment per physical Proxmox platform
- import only confirmed existing VMs
- keep resource definitions minimal
- use lifecycle.ignore_changes = all during the first import wave
- never run apply blindly after import
- always inspect plan after import

## Wave 1 scope

### BM1
- harbor (vmid 109)
- jenkins (vmid 111)

### BM2
- teleport-bastion (vmid 105)
- k3s-master-01 (vmid 106)
- k3s-worker-01 (vmid 107)
- k3s-worker-02 (vmid 108)

## Expected import pattern
```bash
terraform import 'proxmox_vm_qemu.existing_vms["VM_NAME"]' NODE_NAME/qemu/VMID

## After import
- run terraform state list
- run terraform plan
- inspect drift carefully
- only then decide whether to refine resource attributes
