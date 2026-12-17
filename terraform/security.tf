resource "yandex_vpc_security_group" "cluster" {
  name       = "itmoiac-sg"
  network_id = yandex_vpc_network.cluster.id

  ingress {
    protocol          = "ANY"
    predefined_target = "self_security_group"
  }

  ingress {
    protocol       = "TCP"
    port           = 22
    v4_cidr_blocks = ["${var.ssh_ip}/32"]
  }

  egress {
    protocol       = "ANY"
    v4_cidr_blocks = ["0.0.0.0/0"]
  }
}