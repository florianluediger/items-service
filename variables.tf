variable "aws_region" {
  description = "AWS-Region"
  type        = string
  default     = "eu-central-1"
}

variable "project_name" {
  description = "Präfix für Ressourcennamen"
  type        = string
  default     = "shop"
}

variable "allowed_account_id" {
  description = "ID des Ziel-Accounts. Terraform bricht ab, wenn ein anderer Account aktiv ist."
  type        = string

  validation {
    condition     = can(regex("^[0-9]{12}$", var.allowed_account_id))
    error_message = "allowed_account_id muss eine 12-stellige AWS-Account-ID sein."
  }
}
