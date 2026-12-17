variable "cloud_id" {
  description = "Yandex Cloud ID"
  type        = string
}

variable "folder_id" {
  description = "Yandex Cloud folder ID"
  type        = string
}

variable "zone" {
  description = "Yandex Cloud availability zone"
  type        = string
  default     = "ru-central1-a"
}

variable "ssh_public_key" {
  description = "Public SSH key for virtual machines"
  type        = string
}

variable "ssh_ip" {
  description = "Public IPv4 address allowed to access SSH"
  type        = string

  validation {
    condition     = can(cidrnetmask("${var.ssh_ip}/32"))
    error_message = "Expected a single IPv4 address."
  }
}