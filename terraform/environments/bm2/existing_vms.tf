resource "proxmox_vm_qemu" "existing_vms" {
  for_each = var.managed_vms

  name               = each.key
  target_node        = each.value.target_node
  vmid               = each.value.vmid
  description        = "Imported existing VM (${each.value.role})"
  start_at_node_boot = true
  lifecycle {
    ignore_changes = all
  }
}
