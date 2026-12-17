output "public_ips" {
  value = {
    for name, vm in yandex_compute_instance.node :
    name => vm.network_interface[0].nat_ip_address
  }
}