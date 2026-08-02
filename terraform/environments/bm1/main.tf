module "managed_vms" {
  source = "../../modules/proxmox_vm"

  for_each = var.managed_vms

  name        = each.key
  platform_id = var.platform_id
  target_node = each.value.target_node
  vmid        = each.value.vmid
  role        = each.value.role
  ip          = each.value.ip
  managed_by  = each.value.managed_by
}
