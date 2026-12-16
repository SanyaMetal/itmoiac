terraform {
  required_version = ">= 1.15.0, < 2.0.0"

  required_providers {
    yandex = {
      source  = "yandex-cloud/yandex"
      version = "0.266.0"
    }
  }
}