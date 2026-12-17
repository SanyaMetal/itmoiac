locals {
  nodes = {
    k8s-master = {
      ip     = "10.10.0.10"
      cores  = 2
      memory = 4
    }

    k8s-worker = {
      ip     = "10.10.0.11"
      cores  = 2
      memory = 4
    }
  }
}

resource "yandex_compute_instance" "node" {
  for_each = local.nodes

  name                      = each.key
  hostname                  = each.key
  zone                      = var.zone
  platform_id               = "standard-v3"
  allow_stopping_for_update = true

  resources {
    cores  = each.value.cores
    memory = each.value.memory
  }

  boot_disk {
    initialize_params {
      image_id = "fd8e2h8kd8euaq14ugvh"
      size     = 20
      type     = "network-hdd"
    }
  }

  network_interface {
    subnet_id          = yandex_vpc_subnet.cluster.id
    ip_address         = each.value.ip
    nat                = true
    security_group_ids = [yandex_vpc_security_group.cluster.id]
  }

  metadata = {
    ssh-keys = "ubuntu:${trimspace(var.ssh_public_key)}"
  }
}