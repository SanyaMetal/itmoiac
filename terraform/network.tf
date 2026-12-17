resource "yandex_vpc_network" "cluster" {
  name = "itmoiac-network"
}

resource "yandex_vpc_subnet" "cluster" {
  name           = "itmoiac-subnet"
  zone           = var.zone
  network_id     = yandex_vpc_network.cluster.id
  v4_cidr_blocks = ["10.10.0.0/24"]
}