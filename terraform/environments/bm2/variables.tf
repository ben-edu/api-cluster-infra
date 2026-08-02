variable "platform_id" {
  type    = string
  default = "bm2"
}

variable "pm_api_url" {
  type        = string
  description = "Proxmox API URL"
}

variable "pm_api_token_id" {
  type        = string
  description = "Proxmox API token ID"
}

variable "pm_api_token_secret" {
  type        = string
  sensitive   = true
  description = "Proxmox API token secret"
}

variable "pm_tls_insecure" {
  type        = bool
  default     = true
  description = "Set to false later if certificate trust is in place"
}

variable "managed_vms" {
  type = map(object({
    vmid        = number
    target_node = string
    role        = string
    ip          = string
    managed_by  = string
  }))
  default = {}
}
