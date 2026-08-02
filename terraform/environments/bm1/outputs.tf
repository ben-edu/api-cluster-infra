output "platform_id" {
  value = var.platform_id
}

output "managed_vms" {
  value = {
    for name, mod in module.managed_vms :
    name => mod.vm_metadata
  }
}
