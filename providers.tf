provider "aws" {
  allowed_account_ids = [var.allowed_account_id]
  region              = var.aws_region

  default_tags {
    tags = {
      Project     = var.project_name
      Service     = "items-service"
      Environment = "prod"
      ManagedBy   = "terraform"
      Repository  = "github.com/florianluediger/items-service"
    }
  }
}
