terraform {
  required_version = ">= 1.6.0, < 2.0.0"
}

locals {
  environment = "prod"
}

output "environment" {
  value = local.environment
}
